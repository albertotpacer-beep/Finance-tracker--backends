"""Read-only endpoint for viewing demo records owned by the current user."""

# TODO: Demo record creation is intentionally not exposed through GET. Add a
# separate explicit write endpoint only if demo seeding is enabled for users.

from pydantic import BaseModel, ConfigDict
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.budget import Budget
from app.models.notification import Notification
from app.models.preference import Preferences
from app.models.savings_goal import SavingsGoal
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.budget import BudgetRead
from app.schemas.goal import SavingsGoalRead
from app.schemas.notification import NotificationRead
from app.schemas.preference import PreferencesRead
from app.schemas.transaction import TransactionRead

router = APIRouter(prefix="/demo", tags=["Demo"])


class DemoDataRead(BaseModel):
    """Demo records present for a user; absent records are returned as empty/null."""

    transactions: list[TransactionRead]
    budget: BudgetRead | None
    goal: SavingsGoalRead | None
    notification: NotificationRead | None
    preferences: PreferencesRead | None

    model_config = ConfigDict(from_attributes=True)


@router.get(
    "",
    response_model=DemoDataRead,
    summary="Get demo data",
    description="Read the demo records belonging to the authenticated user. This endpoint does not create or modify data.",
)
def get_demo_data(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DemoDataRead:
    """Return existing per-user demo records without making database changes."""
    prefix = f"demo-{current_user.id}-"
    transactions = list(
        db.scalars(
            select(Transaction)
            .where(
                Transaction.user_id == current_user.id,
                Transaction.id.like(f"{prefix}%"),
            )
            .order_by(Transaction.date.desc(), Transaction.created_at.desc())
        ).all()
    )
    budget = db.scalar(
        select(Budget).where(
            Budget.user_id == current_user.id,
            Budget.id == f"{prefix}food-budget",
        )
    )
    goal = db.scalar(
        select(SavingsGoal)
        .options(selectinload(SavingsGoal.contributions))
        .where(
            SavingsGoal.user_id == current_user.id,
            SavingsGoal.id == f"{prefix}holiday-goal",
        )
    )
    notification = db.scalar(
        select(Notification).where(
            Notification.user_id == current_user.id,
            Notification.id == f"{prefix}welcome-notification",
        )
    )
    preferences = db.scalar(
        select(Preferences).where(Preferences.user_id == current_user.id)
    )
    return DemoDataRead(
        transactions=transactions,
        budget=budget,
        goal=goal,
        notification=notification,
        preferences=preferences,
    )
