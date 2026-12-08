"""Read-only endpoints for savings goals and their contributions."""

# TODO: Add goal create/update/delete and contribution create/list routes.
# Every operation must verify that the goal belongs to the authenticated user.

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.savings_goal import SavingsGoal
from app.models.user import User
from app.schemas.goal import SavingsGoalRead

router = APIRouter(prefix="/goals", tags=["Savings goals"])


@router.get(
    "",
    response_model=list[SavingsGoalRead],
    summary="List savings goals",
    description="List the authenticated user's savings goals with their contributions.",
)
def list_goals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SavingsGoal]:
    """Return the current user's goals with their contributions."""
    statement = (
        select(SavingsGoal)
        .options(selectinload(SavingsGoal.contributions))
        .where(SavingsGoal.user_id == current_user.id)
        .order_by(SavingsGoal.target_date)
    )
    return list(db.scalars(statement).all())


@router.get(
    "/{goal_id}",
    response_model=SavingsGoalRead,
    summary="Get a savings goal",
    responses={404: {"description": "Goal not found"}},
)
def get_goal(
    goal_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SavingsGoal:
    """Return one owned goal with its contributions."""
    statement = (
        select(SavingsGoal)
        .options(selectinload(SavingsGoal.contributions))
        .where(
            SavingsGoal.id == goal_id,
            SavingsGoal.user_id == current_user.id,
        )
    )
    goal = db.scalar(statement)
    if goal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found",
        )
    return goal
