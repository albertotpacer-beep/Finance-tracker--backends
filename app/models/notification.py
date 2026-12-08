# Future notification table fields:
# - id: frontend notification identifier.
# - user_id: account receiving the notification.
# - title: short notification heading.
# - body: notification detail shown to the user.
# - time: creation timestamp used to show when it arrived.
# - kind: "budget", "savings", "payment", or "income".
# - read: whether the user has read the notification.

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Enum as SqlEnum

from app.db.base import Base
from app.models.enums import NotificationKind


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = (
        CheckConstraint(
            "kind IN ('budget', 'savings', 'payment', 'income')",
            name="ck_notifications_kind",
        ),
    )

    # Frontend notification identifier.
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # Account receiving this notification.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Short notification heading.
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    # Notification detail.
    body: Mapped[str] = mapped_column(Text, nullable=False)
    # Timestamp used to show when the notification arrived.
    time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    # Notification category.
    kind: Mapped[NotificationKind] = mapped_column(
        SqlEnum(
            NotificationKind,
            values_callable=lambda values: [value.value for value in values],
            native_enum=False,
        ),
        nullable=False,
    )
    # Whether the user has read the notification.
    read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
