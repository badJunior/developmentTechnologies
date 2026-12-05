from dataclasses import dataclass

from booking.domain.models import UserId


@dataclass(frozen=True, slots=True)
class User:
    id: UserId
    email: str
    name: str
    password_hash: str
    role: str = "visitor"
