from typing import Annotated

from fastapi import Depends

from booking.adapters.in_memory_repository import InMemoryBookingRepository
from booking.adapters.in_memory_user_repository import InMemoryUserRepository
from booking.adapters.rabbitmq_publisher import RabbitMqEventBus
from booking.adapters.system_clock import SystemClock, UuidIdGenerator
from booking.config import Settings, get_settings
from booking.services.booking_service import BookingService
from booking.services.policies import policy_for

_repo = InMemoryBookingRepository()
_users = InMemoryUserRepository()


def get_booking_repository() -> InMemoryBookingRepository:
    return _repo


def get_user_repository() -> InMemoryUserRepository:
    return _users


def get_event_bus(
    settings: Annotated[Settings, Depends(get_settings)],
) -> RabbitMqEventBus:
    return RabbitMqEventBus(str(settings.broker_url))


async def get_booking_service(
    events: Annotated[RabbitMqEventBus, Depends(get_event_bus)],
) -> BookingService:
    return BookingService(
        repository=_repo,
        clock=SystemClock(),
        ids=UuidIdGenerator(),
        policy_for=policy_for,
        events=events,
    )
