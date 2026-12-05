from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from booking.adapters.in_memory_repository import InMemoryBookingRepository
from booking.api.dependencies import get_booking_repository, get_booking_service
from booking.api.security import CurrentUser, require_user
from booking.domain.errors import (
    BookingTooLong,
    InvalidPeriod,
    OutsideWorkingHours,
    SeatAlreadyBooked,
)
from booking.domain.models import Booking, BookingRequest, SeatId, SeatKind, TimeRange
from booking.domain.rules import WorkingHours
from booking.services.booking_service import BookingService
from booking.services.policies import policy_for

router = APIRouter(prefix="/v1", tags=["bookings"])


@dataclass(frozen=True, slots=True)
class SeatDefinition:
    id: str
    code: str
    kind: SeatKind
    capacity: int


SEATS: tuple[SeatDefinition, ...] = (
    SeatDefinition(
        id="11111111-1111-1111-1111-111111111111",
        code="desk-1",
        kind=SeatKind.DESK,
        capacity=1,
    ),
    SeatDefinition(
        id="22222222-2222-2222-2222-222222222221",
        code="room-a",
        kind=SeatKind.MEETING_ROOM,
        capacity=8,
    ),
)


class CreateBookingRequest(BaseModel):
    seat_id: UUID
    starts_at: datetime
    ends_at: datetime


class BookingResponse(BaseModel):
    id: str
    seat_id: str
    user_id: str
    starts_at: datetime
    ends_at: datetime
    status: str = "confirmed"


class BusyInterval(BaseModel):
    starts_at: datetime
    ends_at: datetime


class SeatResponse(BaseModel):
    id: str
    code: str
    kind: str
    capacity: int
    is_available: bool
    is_fully_booked: bool
    busy_intervals: list[BusyInterval]


class SeatListResponse(BaseModel):
    items: list[SeatResponse]


@router.get("/seats", response_model=SeatListResponse)
async def list_seats(
    day: Annotated[date | None, Query(alias="date")] = None,
    repository: InMemoryBookingRepository = Depends(get_booking_repository),
) -> SeatListResponse:
    target_day = day or date.today()
    bookings = await repository.list_all()

    result: list[SeatResponse] = []
    for seat in SEATS:
        busy = [
            booking
            for booking in bookings
            if booking.seat_id == seat.id and _covers_day(booking.period, target_day)
        ]
        hours = policy_for(seat.kind).working_hours
        opens_at, closes_at = _working_minutes(hours)
        intervals = _clipped_intervals(busy, target_day, opens_at, closes_at)
        fully_booked = _is_fully_booked(intervals, opens_at, closes_at)

        result.append(
            SeatResponse(
                id=seat.id,
                code=seat.code,
                kind=seat.kind,
                capacity=seat.capacity,
                is_available=not fully_booked,
                is_fully_booked=fully_booked,
                busy_intervals=[
                    BusyInterval(
                        starts_at=booking.period.starts_at,
                        ends_at=booking.period.ends_at,
                    )
                    for booking in busy
                ],
            )
        )
    return SeatListResponse(items=result)


@router.post("/bookings", response_model=BookingResponse, status_code=201)
async def create_booking(
    payload: CreateBookingRequest,
    user: Annotated[CurrentUser, Depends(require_user)],
    service: Annotated[BookingService, Depends(get_booking_service)],
) -> BookingResponse:
    seat = next((item for item in SEATS if item.id == str(payload.seat_id)), None)
    if seat is None:
        raise HTTPException(status_code=404, detail="Место не найдено")

    if payload.starts_at.utcoffset() is None or payload.ends_at.utcoffset() is None:
        raise HTTPException(
            status_code=422,
            detail="Укажите часовой пояс во времени бронирования",
        )

    request = BookingRequest(
        seat_id=SeatId(seat.id),
        user_id=user.id,
        period=TimeRange(payload.starts_at, payload.ends_at),
    )

    try:
        booking = await service.create(request, seat_kind=seat.kind)
    except SeatAlreadyBooked as error:
        raise HTTPException(
            status_code=409,
            detail="Это место уже занято на выбранное время",
        ) from error
    except OutsideWorkingHours as error:
        raise HTTPException(
            status_code=422,
            detail="Время бронирования вне рабочих часов (08:00–22:00)",
        ) from error
    except BookingTooLong as error:
        raise HTTPException(
            status_code=422,
            detail="Слишком длинная бронь для этого места",
        ) from error
    except InvalidPeriod as error:
        raise HTTPException(
            status_code=422,
            detail=f"Некорректный интервал бронирования: {error}",
        ) from error

    return BookingResponse(
        id=str(booking.id),
        seat_id=str(booking.seat_id),
        user_id=str(booking.user_id),
        starts_at=booking.period.starts_at,
        ends_at=booking.period.ends_at,
    )


def _covers_day(period: TimeRange, day: date) -> bool:
    last_moment = period.ends_at - timedelta(microseconds=1)
    return period.starts_at.date() <= day <= last_moment.date()


def _working_minutes(hours: WorkingHours) -> tuple[int, int]:
    opens_at = hours.opens_at.hour * 60 + hours.opens_at.minute
    closes_at = hours.closes_at.hour * 60 + hours.closes_at.minute
    return opens_at, closes_at


def _clipped_intervals(
    bookings: list[Booking],
    day: date,
    opens_at: int,
    closes_at: int,
) -> list[tuple[int, int]]:
    intervals: list[tuple[int, int]] = []
    for booking in bookings:
        start = booking.period.starts_at
        end = booking.period.ends_at
        starts = start.hour * 60 + start.minute if start.date() == day else opens_at
        ends = end.hour * 60 + end.minute if end.date() == day else closes_at
        starts = max(opens_at, starts)
        ends = min(closes_at, ends)
        if starts < ends:
            intervals.append((starts, ends))
    return sorted(intervals)


def _is_fully_booked(intervals: list[tuple[int, int]], opens_at: int, closes_at: int) -> bool:
    cursor = opens_at
    for starts, ends in intervals:
        if starts > cursor:
            return False
        cursor = max(cursor, ends)
        if cursor >= closes_at:
            return True
    return cursor >= closes_at

