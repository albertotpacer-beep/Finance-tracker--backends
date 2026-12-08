from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


@dataclass(frozen=True)
class Settings:
    database_url: str
    auth_secret_key: str | None
    access_token_expire_minutes: int


@lru_cache
def get_settings() -> Settings:
    database_url = os.getenv("Database_URL")
    if not database_url:
        raise RuntimeError("Database_URL is missing")

    secret_key = os.getenv("AUTH_SECRET_KEY")
    if secret_key is not None and len(secret_key) < 32:
        raise RuntimeError("AUTH_SECRET_KEY must be at least 32 characters long")

    try:
        token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    except ValueError as exc:
        raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be a positive integer") from exc
    if token_expire_minutes <= 0:
        raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be a positive integer")

    return Settings(
        database_url=database_url,
        auth_secret_key=secret_key,
        access_token_expire_minutes=token_expire_minutes,
    )