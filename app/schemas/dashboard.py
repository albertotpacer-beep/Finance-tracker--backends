"""Response schema for the account dashboard."""

# Decimal keeps dashboard totals precise.
from decimal import Decimal

# BaseModel defines the dashboard response structure.
from pydantic import BaseModel

# Nested response schemas provide the dashboard's detailed records.
from app.schemas.goal import SavingsGoalRead
from app.schemas.notification import NotificationRead
from app.schemas.transaction import TransactionRead


class DashboardSummary(BaseModel):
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
