from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app import routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Async engine requires run_sync to create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="CSV Import Service API",
    description="APIs for uploading and processing large CSV files",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.include_router(routes.router, prefix="/uploads", tags=["Uploads"])