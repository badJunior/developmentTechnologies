from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field, field_validator

from booking.adapters.in_memory_user_repository import InMemoryUserRepository
from booking.api.dependencies import get_user_repository
from booking.api.security import CurrentUser, require_user
from booking.config import Settings, get_settings
from booking.domain.models import UserId
from booking.domain.users import User
from booking.services.passwords import hash_password, verify_password
from booking.services.tokens import InvalidTokenError, create_token_pair, decode_token

router = APIRouter(prefix="/v1/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def _clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("name is required")
        return cleaned


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


@router.post("/register", response_model=AuthResponse, status_code=201)
async def register(
    payload: RegisterRequest,
    users: InMemoryUserRepository = Depends(get_user_repository),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    email = str(payload.email).lower()
    if await users.find_by_email(email) is not None:
        raise HTTPException(status_code=409, detail="Пользователь с таким email уже зарегистрирован")

    user = User(
        id=UserId(str(uuid4())),
        email=email,
        name=payload.name,
        password_hash=hash_password(payload.password),
    )
    await users.add(user)
    return _auth_response(user, settings)


@router.post("/token", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    users: InMemoryUserRepository = Depends(get_user_repository),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    user = await users.find_by_email(str(payload.email).lower())
    if user is None or not verify_password(user.password_hash, payload.password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    return _auth_response(user, settings)


@router.post("/refresh", response_model=AuthResponse)
async def refresh(
    payload: RefreshRequest,
    users: InMemoryUserRepository = Depends(get_user_repository),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    try:
        claims = decode_token(payload.refresh_token, settings, expected_type="refresh")
    except InvalidTokenError as error:
        raise HTTPException(status_code=401, detail="Токен недействителен или истёк") from error

    user = await users.find_by_id(UserId(str(claims["sub"])))
    if user is None:
        raise HTTPException(status_code=401, detail="Пользователь не найден")
    return _auth_response(user, settings)


@router.get("/me", response_model=UserResponse)
async def me(user: CurrentUser = Depends(require_user)) -> UserResponse:
    return UserResponse(id=str(user.id), email=user.email, name=user.name, role=user.role)


def _auth_response(user: User, settings: Settings) -> AuthResponse:
    tokens = create_token_pair(user, settings)
    return AuthResponse(
        access_token=tokens.access_token,
        refresh_token=tokens.refresh_token,
        expires_in=tokens.expires_in,
        user=UserResponse(id=str(user.id), email=user.email, name=user.name, role=user.role),
    )
