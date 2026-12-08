"""Read-only endpoints for a user's budgets."""

# TODO: Complete budget management with create/update/delete routes, while
# enforcing ownership, validating categories, and handling duplicate categories.

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.budget import Budget
from app.models.user import User
from app.schemas.budget import BudgetRead

router = APIRouter(prefix="/budgets", tags=["Budgets"])


@router.get(
    "",
    response_model=list[BudgetRead],
    summary="List budgets",
    description="List budgets belonging to the authenticated user.",
)
def list_budgets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Budget]:
    """Return all budgets owned by the current user."""
    statement = (
        select(Budget)
        .where(Budget.user_id == current_user.id)
        .order_by(Budget.category_id)
    )
    return list(db.scalars(statement).all())


@router.get(
    "/{budget_id}",
    response_model=BudgetRead,
    summary="Get a budget",
    responses={404: {"description": "Budget not found"}},
)
def get_budget(
    budget_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Budget:
    """Return one budget if it belongs to the current user."""
    statement = select(Budget).where(
        Budget.id == budget_id,
        Budget.user_id == current_user.id,
    )
    budget = db.scalar(statement)
    if budget is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found",
        )
    return budget
