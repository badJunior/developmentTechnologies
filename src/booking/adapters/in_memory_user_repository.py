from booking.domain.models import UserId
from booking.domain.users import User


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    async def add(self, user: User) -> None:
        self._users[user.email] = user

    async def find_by_email(self, email: str) -> User | None:
        return self._users.get(email.lower())

    async def find_by_id(self, user_id: UserId) -> User | None:
        return next((user for user in self._users.values() if user.id == user_id), None)

    def clear(self) -> None:
        self._users.clear()
