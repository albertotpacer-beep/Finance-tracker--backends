"""Response schema for the account dashboard."""

from datetime import date

# Decimal keeps dashboard totals precise.
from decimal import Decimal

# BaseModel defines the dashboard response structure.
from pydantic import BaseModel, Field

# Nested response schemas provide the dashboard's detailed records.
from app.models.enums import CategoryId, PaymentMethod, TransactionType
from app.schemas.goal import SavingsGoalRead
from app.schemas.notification import NotificationRead
from app.schemas.transaction import TransactionRead


class MonthlyCashFlow(BaseModel):
    month: str
    income: Decimal
    expenses: Decimal


class SpendingCategory(BaseModel):
    category_id: CategoryId
    label: str
    amount: Decimal
    percentage: Decimal


class DashboardTransactionCreate(BaseModel):
    id: str | None = Field(default=None, min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=120)
    amount: Decimal = Field(gt=0)
    type: TransactionType
    category_id: CategoryId
    date: date
    method: PaymentMethod
    notes: str | None = None


class DashboardSummary(BaseModel):
    full_name: str
    # Current account balance.
    total_balance: Decimal
    # Total income for the current month.
    monthly_income: Decimal
    # Total expenses for the current month.
    monthly_expenses: Decimal
    # Current saved amount across goals.
    savings_total: Decimal
    # Most recent transactions shown on the dashboard.
    recent_transactions: list[TransactionRead]
    # Savings goals shown on the dashboard.
    savings_goals: list[SavingsGoalRead]
    # Recent notifications shown on the dashboard.
    notifications: list[NotificationRead]
    monthly_cash_flow: list[MonthlyCashFlow]
    spending_breakdown: list[SpendingCategory]
    active_budgets: int
    active_goals: int
