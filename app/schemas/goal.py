"""Request and response schemas for savings goals and contributions."""

# Postpones evaluation of type annotations, including references between schemas.
from __future__ import annotations

# Date represents the goal deadline or contribution date.
from datetime import date, datetime

# Decimal keeps monetary targets and contributions precise.
from decimal import Decimal

# BaseModel defines schemas, ConfigDict supports ORM serialization,
# Field validates positive amounts, and Field defaults lists safely.
from pydantic import BaseModel, ConfigDict, Field

# Restricts goal categories to the supported choices.
from app.models.enums import GoalCategory


class GoalContributionCreate(BaseModel):
    # Savings goal receiving this contribution.
    goal_id: str
    # Date the contribution was recorded.
    date: date
    # Positive amount added to the goal.
    amount: Decimal = Field(gt=0)


class GoalContributionRead(GoalContributionCreate):
    # Frontend or database identifier for the contribution.
    id: str

    model_config = ConfigDict(from_attributes=True)


class SavingsGoalCreate(BaseModel):
    # Account that owns the savings goal.
    user_id: int
    # Frontend goal identifier.
    id: str
    # Goal name displayed in the goals page.
    name: str
    # Goal category, such as travel, education, or home.
    category: GoalCategory
    # Positive amount the user is saving toward.
    target: Decimal = Field(gt=0)
    # Date by which the user plans to reach the target.
    target_date: date


class SavingsGoalUpdate(BaseModel):
    # Optional values; provide only the fields to change.
    name: str | None = None
    category: GoalCategory | None = None
    target: Decimal | None = Field(default=None, gt=0)
    target_date: date | None = None


class SavingsGoalRead(SavingsGoalCreate):
    # Timestamp when the goal was created.
    created_at: datetime
    # Contributions recorded for this goal.
    contributions: list[GoalContributionRead] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
