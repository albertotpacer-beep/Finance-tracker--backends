from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.transaction import TransactionCreate, TransactionRead

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get(
    "",
    response_model=list[TransactionRead],
    summary="List a user's transactions",
    description="Return the authenticated user's transactions in reverse chronological order.",
)
def list_transactions(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Transaction]:
    """List the current user's transactions with bounded pagination."""
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="skip must be non-negative and limit must be between 1 and 500",
        )

    statement = (
        select(Transaction)
        .where(Transaction.user_id == current_user.id)
        .order_by(Transaction.date.desc(), Transaction.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(statement).all())


@router.get(
    "/{transaction_id}",
    response_model=TransactionRead,
    summary="Get a transaction",
    responses={404: {"description": "Transaction not found"}},
)
def get_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Transaction:
    """Return one transaction owned by the authenticated user."""
    transaction = db.scalar(
        select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == current_user.id,
        )
    )
    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )
    return transaction


@router.post(
    "",
    response_model=TransactionRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a transaction",
    responses={
        409: {"description": "A transaction with this ID already exists"},
    },
)
def create_transaction(
    payload: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Transaction:
    """Create a transaction owned by the authenticated user."""
    transaction_id = payload.id or str(uuid4())
    if db.get(Transaction, transaction_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A transaction with this ID already exists",
        )

    transaction = Transaction(
        id=transaction_id,
        user_id=current_user.id,
        name=payload.name,
        amount=payload.amount,
        type=payload.type,
        category_id=payload.category_id,
        date=payload.date,
        method=payload.method,
        notes=payload.notes,
    )
    db.add(transaction)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A transaction with this ID already exists",
        ) from exc
    db.refresh(transaction)
    return transaction
