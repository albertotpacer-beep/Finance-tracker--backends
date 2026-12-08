from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from datetime import timedelta

from app.core.config import get_settings

_SCRYPT_N: int = 2**14
_SCRYPT_R: int = 8
_SCRYPT_P: int = 1
_SCRYPT_LENGTH: int = 32
_SCRYPT_SALT_LENGTH: int = 16
_SCRYPT_MAX_MEMORY: int = 64 * 1024 * 1024


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(_SCRYPT_SALT_LENGTH)
    password_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=_SCRYPT_LENGTH,
        maxmem=_SCRYPT_MAX_MEMORY,
    )
    return "scrypt${}${}${}${}${}".format(
        _SCRYPT_N,
        _SCRYPT_R,
        _SCRYPT_P,
        _encode_bytes(salt),
        _encode_bytes(password_hash),
    )


def verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, n, r, p, salt_value, hash_value = password_hash.split("$")
        if algorithm != "scrypt":
            return False
        n_value, r_value, p_value = int(n), int(r), int(p)
        if (n_value, r_value, p_value) != (_SCRYPT_N, _SCRYPT_R, _SCRYPT_P):
            return False
        salt = _decode_bytes(salt_value)
        expected_hash = _decode_bytes(hash_value)
        actual_hash = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=n_value,
            r=r_value,
            p=p_value,
            dklen=len(expected_hash),
            maxmem=_SCRYPT_MAX_MEMORY,
        )
    except (ValueError, TypeError, UnicodeEncodeError):
        return False
    return hmac.compare_digest(actual_hash, expected_hash)


def create_access_token(
    subject: str | int,
    expires_delta: timedelta | None = None,
) -> str:
    settings = get_settings()
    if not settings.auth_secret_key:
        raise RuntimeError("AUTH_SECRET_KEY is required to issue access tokens")

    now = int(time.time())
    expires_at = now + int(
        expires_delta.total_seconds()
        if expires_delta is not None
        else settings.access_token_expire_minutes * 60
    )
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"sub": str(subject), "iat": now, "exp": expires_at}
    encoded_header = _encode_json(header)
    encoded_payload = _encode_json(payload)
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    signature = hmac.new(
        settings.auth_secret_key.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()
    return f"{encoded_header}.{encoded_payload}.{_encode_bytes(signature)}"


def verify_access_token(token: str) -> dict[str, str | int]:
    settings = get_settings()
    if not settings.auth_secret_key:
        raise RuntimeError("AUTH_SECRET_KEY is required to verify access tokens")

    try:
        encoded_header, encoded_payload, encoded_signature = token.split(".")
        header = json.loads(_decode_bytes(encoded_header))
        payload = json.loads(_decode_bytes(encoded_payload))
        if not isinstance(header, dict) or header.get("alg") != "HS256":
            raise ValueError
        signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
        expected_signature = hmac.new(
            settings.auth_secret_key.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()
        if not hmac.compare_digest(_decode_bytes(encoded_signature), expected_signature):
            raise ValueError
        if not isinstance(payload, dict) or not isinstance(payload.get("sub"), str):
            raise ValueError
        expires_at = payload.get("exp")
        if not isinstance(expires_at, int) or expires_at <= int(time.time()):
            raise ValueError
        return payload
    except (ValueError, TypeError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid or expired access token") from exc


def _encode_json(value: dict[str, str | int]) -> str:
    return _encode_bytes(json.dumps(value, separators=(",", ":")).encode("utf-8"))


def _encode_bytes(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _decode_bytes(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))