from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Enum as SqlEnum

from app.db.base import Base
from app.models.enums import CategoryId, PaymentMethod, TransactionType


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_transactions_positive_amount"),
        CheckConstraint(
            "type IN ('income', 'expense')",
            name="ck_transactions_type",
        ),
        CheckConstraint(
            "method IN ('Debit card', 'Credit card', 'Apple Pay', "
            "'Bank transfer', 'Direct debit', 'Cash')",
            name="ck_transactions_payment_method",
        ),
    )

    # Frontend transaction ID, such as "tx_1".
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # Account that owns this transaction.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Merchant or transaction description shown in the transaction list.
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    # Positive amount; the type field indicates income versus expense.
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    # Either "income" or "expense".
    type: Mapped[TransactionType] = mapped_column(
        SqlEnum(
            TransactionType,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
    )
    # Frontend category key, such as "food" or "salary".
    category_id: Mapped[CategoryId] = mapped_column(
        SqlEnum(
            CategoryId,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
        index=True,
    )
    # Calendar date of the transaction.
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    # Payment method selected in the transaction form.
    method: Mapped[PaymentMethod] = mapped_column(
        SqlEnum(
            PaymentMethod,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
    )
    # Optional note entered by the user.
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Timestamp when this transaction record was created.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
