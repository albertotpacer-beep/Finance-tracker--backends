"""Authenticated endpoint for the account dashboard summary."""

from datetime import date
from decimal import Decimal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.budget import Budget
from app.models.category import Category
from app.models.enums import TransactionType
from app.models.goal_contribution import GoalContribution
from app.models.notification import Notification
from app.models.savings_goal import SavingsGoal
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.dashboard import (
    DashboardSummary,
    DashboardTransactionCreate,
    MonthlyCashFlow,
    SpendingCategory,
)
from app.schemas.transaction import TransactionRead

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "",
    response_model=DashboardSummary,
    summary="Get the dashboard summary",
    description=(
        "Return balances, monthly cash flow, spending categories, goals, recent "
        "activity, and notifications for the signed-in user."
    ),
)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardSummary:
    """Assemble the current user's financial dashboard."""
    today = date.today()
    month_start = today.replace(day=1)
    first_history_month = today.year * 12 + today.month - 1 - 5
    history_start = date(first_history_month // 12, first_history_month % 12 + 1, 1)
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
    history_totals = {}
    for offset in range(6):
        month_index = history_start.year * 12 + history_start.month - 1 + offset
        history_totals[(month_index // 12, month_index % 12 + 1)] = {
            "income": Decimal("0"),
            "expense": Decimal("0"),
        }
    history_rows = db.execute(
        select(
            Transaction.date,
            Transaction.type,
            func.sum(Transaction.amount),
        )
        .where(
            Transaction.user_id == current_user.id,
            Transaction.date >= history_start,
            Transaction.date < next_month,
        )
        .group_by(Transaction.date, Transaction.type)
    ).all()
    for transaction_date, transaction_type, amount in history_rows:
        history_totals[(transaction_date.year, transaction_date.month)][
            transaction_type.value
        ] += Decimal(amount)
    monthly_cash_flow = []
    for offset in range(6):
        month_index = history_start.year * 12 + history_start.month - 1 + offset
        month_date = date(month_index // 12, month_index % 12 + 1, 1)
        totals_for_month = history_totals[(month_date.year, month_date.month)]
        monthly_cash_flow.append(
            MonthlyCashFlow(
                month=month_date.strftime("%b"),
                income=totals_for_month["income"],
                expenses=totals_for_month["expense"],
            )
        )
    spending_rows = db.execute(
        select(
            Transaction.category_id,
            Category.label,
            func.sum(Transaction.amount),
        )
        .outerjoin(Category, Category.id == Transaction.category_id)
        .where(
            Transaction.user_id == current_user.id,
            Transaction.type == TransactionType.expense,
            Transaction.date >= month_start,
            Transaction.date < next_month,
        )
        .group_by(Transaction.category_id, Category.label)
        .order_by(Transaction.category_id)
    ).all()
    monthly_expense_total = sum(
        (Decimal(amount) for _, _, amount in spending_rows),
        Decimal("0"),
    )
    spending_breakdown = [
        SpendingCategory(
            category_id=category_id,
            label=label or category_id.value.replace("_", " ").title(),
            amount=Decimal(amount),
            percentage=(
                Decimal(amount) * Decimal("100") / monthly_expense_total
                if monthly_expense_total
                else Decimal("0")
            ),
        )
        for category_id, label, amount in spending_rows
    ]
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
    active_goals = sum(
        sum((contribution.amount for contribution in goal.contributions), Decimal("0"))
        < goal.target
        for goal in goals
    )
    active_budgets = db.scalar(
        select(func.count(Budget.id)).where(Budget.user_id == current_user.id)
    ) or 0
    return DashboardSummary(
        full_name=current_user.full_name,
        total_balance=income - expenses,
        monthly_income=month_totals.get("income", Decimal("0")),
        monthly_expenses=month_totals.get("expense", Decimal("0")),
        savings_total=Decimal(contributions_total),
        recent_transactions=recent_transactions,
        savings_goals=goals,
        notifications=notifications,
        monthly_cash_flow=monthly_cash_flow,
        spending_breakdown=spending_breakdown,
        active_budgets=active_budgets,
        active_goals=active_goals,
    )


@router.post(
    "/transactions",
    response_model=TransactionRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add a transaction from the dashboard",
    responses={409: {"description": "A transaction with this ID already exists"}},
)
def create_dashboard_transaction(
    payload: DashboardTransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Transaction:
    """Create a transaction owned by the signed-in user."""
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
    db.commit()
    db.refresh(transaction)
    return transaction
