from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.profile import ProfileRead
from app.services.profile import get_profile

# TODO: Replace the all-users listing with an authenticated, current-user
# profile endpoint before exposing profile data to non-admin clients.
router = APIRouter(tags=["Profile"])


@router.get(
    "/profile",
    response_model=list[ProfileRead],
    summary="List user profiles",
    description="Return profile details for the users currently stored in the database.",
)
def get_profile_endpoints(db: Session = Depends(get_db)):
    """Return profile details for users in the database."""
    return get_profile(db)