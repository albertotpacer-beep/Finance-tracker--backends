"""Read-only endpoints for a user's notifications."""

# TODO: Add routes to mark notifications read and delete them. Create
# notifications from trusted application events rather than arbitrary user IDs.

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.notification import Notification
from app.models.user import User
from app.schemas.notification import NotificationRead

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get(
    "",
    response_model=list[NotificationRead],
    summary="List notifications",
    description="List the authenticated user's notifications, newest first.",
)
def list_notifications(
    unread_only: bool = Query(
        default=False,
        description="Return only unread notifications",
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Notification]:
    """List the current user's notifications, optionally filtering to unread."""
    statement = select(Notification).where(
        Notification.user_id == current_user.id
    )
    if unread_only:
        statement = statement.where(Notification.read.is_(False))
    return list(
        db.scalars(statement.order_by(Notification.time.desc())).all()
    )
