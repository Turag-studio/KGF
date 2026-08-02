from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.business import Business
from app.services.sheets_sync import sync_business

settings = get_settings()
scheduler = BackgroundScheduler()


def _run_sync_all_businesses() -> None:
    db = SessionLocal()
    try:
        for (business_id,) in db.query(Business.id).all():
            sync_business(db, business_id)
    finally:
        db.close()


def start_scheduler() -> None:
    if not settings.google_sheets_sync_enabled:
        return
    if scheduler.running:
        return
    scheduler.add_job(
        _run_sync_all_businesses,
        "interval",
        minutes=settings.google_sheets_sync_interval_minutes,
        id="sheets_sync",
        replace_existing=True,
    )
    scheduler.start()


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
