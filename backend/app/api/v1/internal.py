from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_owner
from app.db.session import get_db
from app.models.user import User
from app.services.sheets_sync import sync_business

router = APIRouter(prefix="/internal", tags=["internal"])


@router.post("/sheets-sync")
def trigger_sheets_sync(
    db: Session = Depends(get_db),
    user: User = Depends(require_owner),
) -> dict:
    """Manual trigger for the same sync APScheduler runs on its interval."""
    sync_business(db, user.business_id)
    return {"success": True}
