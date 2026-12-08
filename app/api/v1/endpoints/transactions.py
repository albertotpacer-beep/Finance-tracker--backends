from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionRead

router = APIRouter(prefix="/transactions", tags=["transactions"])


# TODO: Bind the account to get_current_user instead of trusting the caller's
# user_id query parameter; add create/update/delete routes with ownership checks.
@router.get(
    "/{transaction}",
    response_model=list[TransactionRead],
    summary="List a user's transactions",
    description=(
        "Return a user's transactions in reverse chronological order. "
        "Use user_id to select the account and skip/limit for pagination."
    ),
    responses={
        422: {
            "description": "Invalid pagination: skip must be non-negative and limit must be between 1 and 500"
        }
    },
)
def list_transactions(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List transactions for a user, newest first, with bounded pagination."""
    # Keep pagination bounded so a request cannot load an unlimited result set.
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="skip must be non-negative and limit must be between 1 and 500",
        )

    return (
        db.query(Transaction)
        .filter(Transaction.user_id == user_id)
        .order_by(Transaction.date.desc(), Transaction.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
