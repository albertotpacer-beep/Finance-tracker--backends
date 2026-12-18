"""Request and response schemas for transactions."""

# Postpones evaluation of type annotations.
from __future__ import annotations

# DateType is the transaction's calendar date; datetime records row creation time.
from datetime import date as DateType, datetime

# Decimal keeps monetary amounts precise.
from decimal import Decimal

# BaseModel defines schemas, ConfigDict supports ORM serialization,
# and Field ensures transaction amounts are positive.
from pydantic import BaseModel, ConfigDict, Field

# Enum types restrict transaction categories, payment methods, and types.
from app.models.enums import CategoryId, PaymentMethod, TransactionType


class TransactionCreate(BaseModel):
    # Frontend transaction identifier, such as "tx_1".
    id: str | None = Field(default=None, min_length=1, max_length=64)
    # Merchant or transaction description.
    name: str = Field(min_length=1, max_length=120)
    # Positive amount; type indicates income versus expense.
    amount: Decimal = Field(gt=0)
    # Either income or expense.
    type: TransactionType
    # Category key, such as food or salary.
    category_id: CategoryId
    # Calendar date of the transaction.
    date: DateType
    # Payment method, such as card, bank transfer, or cash.
    method: PaymentMethod
    # Optional note entered by the user.
    notes: str | None = None


class TransactionUpdate(BaseModel):
    # Optional values; provide only the fields to change.
    name: str | None = Field(default=None, min_length=1, max_length=120)
    amount: Decimal | None = Field(default=None, gt=0)
    type: TransactionType | None = None
    category_id: CategoryId | None = None
    date: DateType | None = None
    method: PaymentMethod | None = None
    notes: str | None = None


class TransactionRead(TransactionCreate):
    # The response always identifies the owner and frontend transaction ID.
    user_id: int
    id: str
    # Timestamp when the transaction record was created.
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
