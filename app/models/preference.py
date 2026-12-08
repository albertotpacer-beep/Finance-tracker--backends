# Future preference table fields:
# - user_id: account these settings belong to.
# - currency: "GBP", "EUR", or "USD".
# - date_format: "dd MMM yyyy", "dd/MM/yyyy", or "MM/dd/yyyy".
# - theme: "dark" or "light".
# - email_notifications / push_notifications: notification delivery settings.
# - budget_alerts / savings_updates / payment_reminders: notification categories.

from __future__ import annotations

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Enum as SqlEnum

from app.db.base import Base
from app.models.enums import Currency, DateFormat, Theme


class Preferences(Base):
    __tablename__ = "preferences"
    __table_args__ = (
        CheckConstraint("currency IN ('GBP', 'EUR', 'USD')", name="ck_preferences_currency"),
        CheckConstraint(
            "date_format IN ('dd MMM yyyy', 'dd/MM/yyyy', 'MM/dd/yyyy')",
            name="ck_preferences_date_format",
        ),
        CheckConstraint("theme IN ('dark', 'light')", name="ck_preferences_theme"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    currency: Mapped[Currency] = mapped_column(
        SqlEnum(
            Currency,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
        default=Currency.gbp,
    )
    date_format: Mapped[DateFormat] = mapped_column(
        SqlEnum(
            DateFormat,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
        default=DateFormat.text,
    )
    theme: Mapped[Theme] = mapped_column(
        SqlEnum(
            Theme,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
        default=Theme.dark,
    )
    email_notifications: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    push_notifications: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    budget_alerts: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    savings_updates: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    payment_reminders: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
