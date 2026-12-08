# Future budget table fields:
# - id: frontend budget identifier (for example "b_food").
# - user_id: account that owns the budget.
# - category_id: expense category being budgeted.
# - limit: spending limit for the selected period.
# - period: "monthly" or "weekly".

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Enum as SqlEnum

from app.db.base import Base
from app.models.enums import BudgetPeriod, CategoryId


class Budget(Base):
    __tablename__ = "budgets"
    __table_args__ = (
        CheckConstraint('"limit" > 0', name="ck_budgets_positive_limit"),
        CheckConstraint("period IN ('monthly', 'weekly')", name="ck_budgets_period"),
        UniqueConstraint("user_id", "category_id", name="uq_budgets_user_category"),
    )

    # Frontend budget identifier, for example "b_food".
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # Account that owns this budget.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Expense category being budgeted.
    category_id: Mapped[CategoryId] = mapped_column(
        SqlEnum(
            CategoryId,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        ForeignKey("categories.id"),
        nullable=False,
        index=True,
    )
    # Spending limit for the selected period.
    limit: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    # Budget period: "monthly" or "weekly".
    period: Mapped[BudgetPeriod] = mapped_column(
        SqlEnum(
            BudgetPeriod,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
        default=BudgetPeriod.monthly,
    )
