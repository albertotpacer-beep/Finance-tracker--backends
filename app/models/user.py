from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    # Primary database identifier for the user account.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    # Unique username used to identify the account.
    username: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    # Unique email address used for account contact and sign-in.
    email: Mapped[str] = mapped_column(String(320), nullable=False, unique=True, index=True)
    # Secure hash of the password; never store the raw password.
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    # Whether this account is currently allowed to sign in.
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    # Display name shown in the frontend profile and settings.
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    # Initials shown in the user's avatar.
    initials: Mapped[str] = mapped_column(String(8), nullable=False)
    # Subscription plan displayed in the account settings.
    plan: Mapped[str] = mapped_column(String(40), nullable=False, default="Free")
    # Date the user joined, shown as "member since" in the frontend.
    member_since: Mapped[date] = mapped_column(Date, nullable=False, server_default=func.current_date())
    # Timestamp when the account row was first created.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    # Timestamp automatically refreshed when the account row is updated.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )


Users = User
