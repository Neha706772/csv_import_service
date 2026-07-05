import os
import uuid
import csv
import io

import aiofiles
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Upload, Employee
from app.database import get_db
from app.config import UPLOAD_FOLDER
from app.tasks import process_csv_file
from app.utils import validate_csv_columns, REQUIRED_COLUMNS
from app import schemas

router = APIRouter()

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@router.post("", response_model=schemas.UploadResponse)
async def upload_employees(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")

    raw = await file.read()
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 encoded")

    reader = csv.DictReader(io.StringIO(decoded))
    if not validate_csv_columns(reader.fieldnames):
        raise HTTPException(
            status_code=400,
            detail=f"CSV must contain columns: {', '.join(sorted(REQUIRED_COLUMNS))}",
        )
    total = sum(1 for _ in reader)

    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = os.path.join(UPLOAD_FOLDER, unique_name)

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(raw)

    new_upload = Upload(
        file_name=file.filename,
        status="pending",
        total_records=total,
        processed_records=0,
    )
    db.add(new_upload)
    await db.commit()
    await db.refresh(new_upload)

    # Hand off to Celery worker
    process_csv_file.delay(new_upload.id, file_path)

    return new_upload


@router.get("/{upload_id}", response_model=schemas.UploadResponse)
async def get_upload_status(upload_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Upload).where(Upload.id == upload_id))
    upload = result.scalar_one_or_none()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    return upload


@router.get("/{upload_id}/employees", response_model=list[schemas.EmployeeResponse])
async def get_upload_employees(upload_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Upload).where(Upload.id == upload_id))
    upload = result.scalar_one_or_none()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")

    result = await db.execute(select(Employee).where(Employee.upload_id == upload_id))
    return result.scalars().all()