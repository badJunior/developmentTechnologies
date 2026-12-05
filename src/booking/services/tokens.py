from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import jwt

from booking.config import Settings
from booking.domain.users import User

ALGORITHM = "HS256"


class InvalidTokenError(Exception):
    pass


@dataclass(frozen=True, slots=True)
class TokenPair:
    access_token: str
    refresh_token: str
    expires_in: int


def create_token_pair(user: User, settings: Settings) -> TokenPair:
    access_lifetime = timedelta(minutes=settings.access_token_ttl_minutes)
    refresh_lifetime = timedelta(days=settings.refresh_token_ttl_days)

    access_token = _encode(user, settings, "access", access_lifetime)
    refresh_token = _encode(user, settings, "refresh", refresh_lifetime)
    return TokenPair(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=int(access_lifetime.total_seconds()),
    )


def decode_token(token: str, settings: Settings, expected_type: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret.get_secret_value(),
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub", "type"]},
        )
    except jwt.PyJWTError as error:
        raise InvalidTokenError("invalid or expired token") from error

    if payload.get("type") != expected_type:
        raise InvalidTokenError("unexpected token type")
    return payload


def _encode(user: User, settings: Settings, token_type: str, lifetime: timedelta) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "name": user.name,
        "role": user.role,
        "type": token_type,
        "iat": now,
        "exp": now + lifetime,
    }
    return jwt.encode(payload, settings.jwt_secret.get_secret_value(), algorithm=ALGORITHM)
