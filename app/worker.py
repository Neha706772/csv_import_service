from app.celery_app import celery_app
from app import tasks

__all__ = ["celery_app"]