# Allows postponed evaluation of type annotations.
from __future__ import annotations

# Type used for the notification creation timestamp.
from datetime import datetime

# Base class for Pydantic request and response schemas.
# ConfigDict enables reading response fields from model attributes.
from pydantic import BaseModel, ConfigDict

# Allowed notification categories.
from app.models.enums import NotificationKind


class NotificationCreate(BaseModel):
    # ID of the account receiving the notification.
    user_id: int
    # Short heading displayed in the notification list.
    title: str
    # Detailed notification message.
    body: str
    # Category: budget, savings, payment, or income.
    kind: NotificationKind
    # Whether the notification has been read; new notifications default to unread.
    read: bool = False


class NotificationUpdate(BaseModel):
    # Only provide fields that should be changed.
    title: str | None = None
    body: str | None = None
    kind: NotificationKind | None = None
    read: bool | None = None


class NotificationRead(BaseModel):
    # Unique notification identifier.
    id: str
    # ID of the account receiving the notification.
    user_id: int
    # Short heading displayed in the notification list.
    title: str
    # Detailed notification message.
    body: str
    # Timestamp indicating when the notification was created.
    time: datetime
    # Notification category.
    kind: NotificationKind
    # Whether the notification has been read.
    read: bool

    model_config = ConfigDict(from_attributes=True)