# Future savings-goal table fields:
# - id: frontend goal identifier.
# - user_id: account that owns the goal.
# - name: goal name displayed in the goals page.
# - category: safety, tech, travel, education, vehicle, home, or other.
# - target: amount the user is saving toward.
# - target_date: date by which the user plans to reach the target.
# Contributions belong in a related goal-contributions table.

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Enum as SqlEnum

from app.db.base import Base
from app.models.enums import GoalCategory

if TYPE_CHECKING:
    from app.models.goal_contribution import GoalContribution


class SavingsGoal(Base):
    __tablename__ = "savings_goals"
    __table_args__ = (
        CheckConstraint("target > 0", name="ck_savings_goals_positive_target"),
        CheckConstraint(
            "category IN ('safety', 'tech', 'travel', 'education', 'vehicle', 'home', 'other')",
            name="ck_savings_goals_category",
        ),
    )

    # Frontend goal identifier.
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # Account that owns this goal.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Goal name shown in the goals page.
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    # Goal category.
    category: Mapped[GoalCategory] = mapped_column(
        SqlEnum(
            GoalCategory,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
    )
    # Amount the user is saving toward.
    target: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    # Date by which the user plans to reach the target.
    target_date: Mapped[date] = mapped_column(Date, nullable=False)
    # Timestamp when the goal was created.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    contributions: Mapped[list[GoalContribution]] = relationship(
        back_populates="savings_goal",
        cascade="all, delete-orphan",
    )
