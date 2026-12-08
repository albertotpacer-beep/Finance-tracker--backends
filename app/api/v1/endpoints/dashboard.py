"""Authenticated endpoint for the account dashboard summary."""

from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.goal_contribution import GoalContribution
from app.models.notification import Notification
from app.models.savings_goal import SavingsGoal
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.dashboard import DashboardSummary

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "",
    response_model=DashboardSummary,
    summary="Get the dashboard summary",
    description="Return balances, current-month totals, goals, recent activity, and notifications for the signed-in user.",
)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardSummary:
    """Assemble the current user's financial dashboard."""
    today = date.today()
    month_start = today.replace(day=1)
    next_month = (
        date(today.year + 1, 1, 1)
        if today.month == 12
        else date(today.year, today.month + 1, 1)
    )
    totals = db.execute(
        select(
            Transaction.type,
            func.coalesce(func.sum(Transaction.amount), 0),
        )
        .where(Transaction.user_id == current_user.id)
        .group_by(Transaction.type)
    ).all()
    all_totals = {transaction_type.value: Decimal(amount) for transaction_type, amount in totals}
    monthly_totals = db.execute(
        select(
            Transaction.type,
            func.coalesce(func.sum(Transaction.amount), 0),
        )
        .where(
            Transaction.user_id == current_user.id,
            Transaction.date >= month_start,
            Transaction.date < next_month,
        )
        .group_by(Transaction.type)
    ).all()
    month_totals = {transaction_type.value: Decimal(amount) for transaction_type, amount in monthly_totals}
    contributions_total = db.scalar(
        select(func.coalesce(func.sum(GoalContribution.amount), 0))
        .join(SavingsGoal, SavingsGoal.id == GoalContribution.goal_id)
        .where(SavingsGoal.user_id == current_user.id)
    )
    recent_transactions = list(
        db.scalars(
            select(Transaction)
            .where(Transaction.user_id == current_user.id)
            .order_by(Transaction.date.desc(), Transaction.created_at.desc())
            .limit(5)
        ).all()
    )
    goals = list(
        db.scalars(
            select(SavingsGoal)
            .options(selectinload(SavingsGoal.contributions))
            .where(SavingsGoal.user_id == current_user.id)
            .order_by(SavingsGoal.target_date)
        ).all()
    )
    notifications = list(
        db.scalars(
            select(Notification)
            .where(Notification.user_id == current_user.id)
            .order_by(Notification.time.desc())
            .limit(5)
        ).all()
    )
    income = all_totals.get("income", Decimal("0"))
    expenses = all_totals.get("expense", Decimal("0"))
    return DashboardSummary(
        total_balance=income - expenses,
        monthly_income=month_totals.get("income", Decimal("0")),
        monthly_expenses=month_totals.get("expense", Decimal("0")),
        savings_total=Decimal(contributions_total),
        recent_transactions=recent_transactions,
        savings_goals=goals,
        notifications=notifications,
    )
