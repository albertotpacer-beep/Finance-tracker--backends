# Future profile table fields, if profile data is separated from users:
# - id: profile record identifier.
# - user_id: owning account identifier.
# - full_name: name shown in profile and account settings.
# - email: account email shown in profile and settings.
# - initials: avatar initials shown in the app shell.
# - plan: subscription plan displayed in account settings.
# - member_since: date shown as the account's join date.

from __future__ import annotations

from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Profile(Base):
    __tablename__ = "profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    initials: Mapped[str] = mapped_column(String(8), nullable=False)
    plan: Mapped[str] = mapped_column(String(40), nullable=False, default="Free")
    member_since: Mapped[date] = mapped_column(Date, nullable=False)
