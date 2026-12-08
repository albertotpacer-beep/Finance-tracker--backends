"""Read-only endpoint for the authenticated user's preferences."""

# TODO: Add create/update routes and initialize default preferences at
# registration (or document that clients must create them before reading).

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.preference import Preferences
from app.models.user import User
from app.schemas.preference import PreferencesRead

router = APIRouter(prefix="/preferences", tags=["Preferences"])


@router.get(
    "",
    response_model=PreferencesRead,
    summary="Get account preferences",
    description="Return preferences belonging to the authenticated user.",
    responses={404: {"description": "Preferences have not been created"}},
)
def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Preferences:
    """Return preferences belonging to the current user."""
    statement = select(Preferences).where(
        Preferences.user_id == current_user.id
    )
    preferences = db.scalar(statement)
    if preferences is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Preferences not found",
        )
    return preferences
