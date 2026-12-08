"""Health check endpoint for the API and its database connection."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.session import get_db

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    summary="Check API health",
    description="Confirm the API can reach its configured database.",
    responses={503: {"description": "Database is unavailable"}},
)
def check_health(db: Session = Depends(get_db)) -> dict[str, str]:
    """Return healthy status after a database connectivity check."""
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable",
        ) from exc
    return {"message": "Healthy"}
