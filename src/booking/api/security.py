from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from booking.adapters.in_memory_user_repository import InMemoryUserRepository
from booking.api.dependencies import get_user_repository
from booking.config import Settings, get_settings
from booking.domain.models import UserId
from booking.services.tokens import InvalidTokenError, decode_token

_bearer = HTTPBearer(auto_error=False)


class CurrentUser:
    def __init__(self, id: UserId, email: str, name: str, role: str) -> None:
        self.id = id
        self.email = email
        self.name = name
        self.role = role


async def require_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    settings: Annotated[Settings, Depends(get_settings)],
    users: Annotated[InMemoryUserRepository, Depends(get_user_repository)],
) -> CurrentUser:
    if credentials is None:
        raise _unauthorized("Требуется авторизация")

    try:
        payload = decode_token(credentials.credentials, settings, expected_type="access")
    except InvalidTokenError as error:
        raise _unauthorized("Токен недействителен или истёк") from error

    user = await users.find_by_id(UserId(str(payload["sub"])))
    if user is None:
        raise _unauthorized("Пользователь не найден")

    return CurrentUser(id=user.id, email=user.email, name=user.name, role=user.role)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=401,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )
