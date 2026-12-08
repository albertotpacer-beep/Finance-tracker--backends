# Future category table fields:
# - id: stable category key used by transactions and budgets (for example "food").
# - label: full category name displayed in forms and lists.
# - short: compact name used in charts and summaries.
# - type: whether the category represents "income" or "expense".
# Icons and colors are presentation details and need not be stored.

from __future__ import annotations

from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Enum as SqlEnum

from app.db.base import Base
from app.models.enums import CategoryId, TransactionType


class Category(Base):
    __tablename__ = "categories"
    __table_args__ = (
        CheckConstraint("type IN ('income', 'expense')", name="ck_categories_type"),
    )

    # Stable category identifier used by transactions and budgets.
    id: Mapped[CategoryId] = mapped_column(
        SqlEnum(
            CategoryId,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        primary_key=True,
    )
    # Full label displayed in forms and lists.
    label: Mapped[str] = mapped_column(String(80), nullable=False)
    # Compact label used in summaries.
    short: Mapped[str] = mapped_column(String(24), nullable=False)
    # Whether this category belongs to income or expense.
    type: Mapped[TransactionType] = mapped_column(
        SqlEnum(
            TransactionType,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
    )
