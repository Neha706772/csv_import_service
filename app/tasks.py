import csv

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.celery_app import celery_app
from app.models import Upload, Employee
from app.config import SYNC_DATABASE_URL
from app.utils import validate_csv_columns

sync_engine = create_engine(SYNC_DATABASE_URL)
SyncSessionLocal = sessionmaker(bind=sync_engine, autocommit=False, autoflush=False)


@celery_app.task(name="process_csv_file")
def process_csv_file(upload_id: int, file_path: str):
    db = SyncSessionLocal()
    try:
        upload = db.query(Upload).filter(Upload.id == upload_id).first()
        if not upload:
            return

        upload.status = "processing"
        db.commit()

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)

                if not validate_csv_columns(reader.fieldnames):
                    upload.status = "failed"
                    db.commit()
                    return

                processed = 0
                for row in reader:
                    employee = Employee(
                        upload_id=upload.id,
                        employee_id=row["employee_id"].strip(),
                        name=row["name"].strip(),
                        email=row["email"].strip(),
                        department=row["department"].strip(),
                        salary=row["salary"].strip() or None,
                    )
                    db.add(employee)
                    processed += 1

                    # Commit in batches so processed_records is visible
                    # to pollers mid-run on large files
                    if processed % 500 == 0:
                        upload.processed_records = processed
                        db.commit()

                upload.processed_records = processed
                upload.status = "completed"
                db.commit()

        except Exception:
            db.rollback()
            upload.status = "failed"
            db.commit()
            raise

    finally:
        db.close()