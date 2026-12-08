"""Authenticated endpoints for income and expense summaries."""

from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.category import Category
from app.models.enums import TransactionType
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.analytics import AnalyticsSummary, CategoryBreakdown

router = APIRouter(prefix="/analytics", tags=["Analytics"])


def _period_values(year: int, month: int) -> tuple[date, date, str]:
    """Return the inclusive start and exclusive end dates for a calendar month."""
    start = date(year, month, 1)
    end = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    return start, end, f"{year:04d}-{month:02d}"


@router.get(
    "/summary",
    response_model=AnalyticsSummary,
    summary="Get monthly income and expense totals",
)
def get_analytics_summary(
    year: int = Query(default_factory=lambda: date.today().year, ge=1, le=9999),
    month: int = Query(default_factory=lambda: date.today().month, ge=1, le=12),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalyticsSummary:
    """Calculate income, expenses, and net total for one month."""
    start, end, label = _period_values(year, month)
    rows = db.execute(
        select(Transaction.type, func.coalesce(func.sum(Transaction.amount), 0))
        .where(
            Transaction.user_id == current_user.id,
            Transaction.date >= start,
            Transaction.date < end,
        )
        .group_by(Transaction.type)
    ).all()
    totals = {transaction_type: Decimal(amount) for transaction_type, amount in rows}
    income = totals.get(TransactionType.income, Decimal("0"))
    expenses = totals.get(TransactionType.expense, Decimal("0"))
    return AnalyticsSummary(
        income=income,
        expenses=expenses,
        net=income - expenses,
        period=label,
    )


@router.get(
    "/categories",
    response_model=list[CategoryBreakdown],
    summary="Get monthly totals grouped by category",
)
def get_category_breakdown(
    year: int = Query(default_factory=lambda: date.today().year, ge=1, le=9999),
    month: int = Query(default_factory=lambda: date.today().month, ge=1, le=12),
    transaction_type: TransactionType = Query(default=TransactionType.expense),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[CategoryBreakdown]:
    """Return each category's amount and share of the selected monthly total."""
    start, end, _ = _period_values(year, month)
    rows = db.execute(
        select(
            Transaction.category_id,
            Category.label,
            func.sum(Transaction.amount).label("amount"),
        )
        .outerjoin(Category, Category.id == Transaction.category_id)
        .where(
            Transaction.user_id == current_user.id,
            Transaction.type == transaction_type,
            Transaction.date >= start,
            Transaction.date < end,
        )
        .group_by(Transaction.category_id, Category.label)
        .order_by(Transaction.category_id)
    ).all()
    total = sum((Decimal(row.amount) for row in rows), Decimal("0"))
    return [
        CategoryBreakdown(
            category_id=row.category_id,
            label=row.label or row.category_id.value.replace("_", " ").title(),
            amount=Decimal(row.amount),
            percentage=(
                Decimal(row.amount) * Decimal("100") / total
                if total
                else Decimal("0")
            ),
        )
        for row in rows
    ]
