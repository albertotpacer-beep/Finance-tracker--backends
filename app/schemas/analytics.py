"""Response schemas for financial analytics."""

# Decimal keeps calculated monetary values precise.
from decimal import Decimal

# BaseModel defines validated response schemas.
from pydantic import BaseModel

# Identifies the transaction category represented in a breakdown.
from app.models.enums import CategoryId


class AnalyticsSummary(BaseModel):
    # Total income for the requested period.
    income: Decimal
    # Total expenses for the requested period.
    expenses: Decimal
    # Income minus expenses for the requested period.
    net: Decimal
    # Label or date range identifying the period represented.
    period: str


class CategoryBreakdown(BaseModel):
    # Category identifier for the totals.
    category_id: CategoryId
    # Category display name.
    label: str
    # Total amount for this category.
    amount: Decimal
    # Percentage share of the total for the requested period.
    percentage: Decimal
