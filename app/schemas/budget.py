"""Request and response schemas for budgets."""

# Postpones evaluation of annotations, including forward references.
from __future__ import annotations

# Decimal preserves exact precision for monetary values.
from decimal import Decimal

# BaseModel defines validated schemas, ConfigDict enables ORM serialization,
# and Field adds a positive-value constraint to the spending limit.
from pydantic import BaseModel, ConfigDict, Field

# Enum types restrict category and budget-period values to supported choices.
from app.models.enums import BudgetPeriod, CategoryId


class BudgetCreate(BaseModel):
    # Account that owns the budget.
    user_id: int
    # Expense category being budgeted.
    category_id: CategoryId
    # Positive spending limit for the selected period.
    limit: Decimal = Field(gt=0)
    # Budget period; defaults to monthly.
    period: BudgetPeriod = BudgetPeriod.monthly


class BudgetUpdate(BaseModel):
    # Optional values; provide only the fields to change.
    category_id: CategoryId | None = None
    limit: Decimal | None = Field(default=None, gt=0)
    period: BudgetPeriod | None = None


class BudgetRead(BaseModel):
    # Frontend or database identifier for this budget.
    id: str
    # Account that owns the budget.
    user_id: int
    # Expense category being budgeted.
    category_id: CategoryId
    # Spending limit for the selected period.
    limit: Decimal
    # Budget period.
    period: BudgetPeriod

    model_config = ConfigDict(from_attributes=True)
