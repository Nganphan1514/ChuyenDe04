"""Authenticated & Ownership-Guarded Snapshot File Serving route."""
from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user_or_query_token
from backend.app.core.database import get_db
from backend.app.models.user import User
from backend.app.services.alert_service import resolve_authorized_snapshot_path

router = APIRouter(prefix="/snapshots", tags=["Snapshots"])


@router.get("/{filename}")
def get_snapshot_file(
    filename: str,
    current_user: User = Depends(get_current_user_or_query_token),
    db: Session = Depends(get_db),
):
    file_path = resolve_authorized_snapshot_path(filename, current_user, db)
    return FileResponse(path=str(file_path), media_type="image/jpeg", filename=filename)
