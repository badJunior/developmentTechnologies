from fastapi.testclient import TestClient

DESK_ID = "11111111-1111-1111-1111-111111111111"
ROOM_ID = "22222222-2222-2222-2222-222222222221"


def _auth_headers(client: TestClient, email: str = "booker@example.com") -> dict:
    response = client.post(
        "/v1/auth/register",
        json={"name": "Booker", "email": email, "password": "secret123"},
    )
    assert response.status_code == 201, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def _book(client: TestClient, headers: dict, seat_id: str, date: str, start: str, end: str):
    return client.post(
        "/v1/bookings",
        headers=headers,
        json={
            "seat_id": seat_id,
            "starts_at": f"{date}T{start}:00+00:00",
            "ends_at": f"{date}T{end}:00+00:00",
        },
    )


def test_booking_requires_authentication(client: TestClient) -> None:
    response = client.post(
        "/v1/bookings",
        json={
            "seat_id": DESK_ID,
            "starts_at": "2030-01-15T10:00:00+00:00",
            "ends_at": "2030-01-15T11:00:00+00:00",
        },
    )
    assert response.status_code == 401


def test_seats_response_has_items_wrapper(client: TestClient) -> None:
    payload = client.get("/v1/seats", params={"date": "2030-01-15"}).json()
    assert isinstance(payload, dict)
    assert isinstance(payload["items"], list)
    assert len(payload["items"]) == 2


def test_created_booking_marks_seat_busy_for_selected_date(client: TestClient) -> None:
    headers = _auth_headers(client)
    response = _book(client, headers, DESK_ID, "2030-01-15", "10:00", "11:00")
    assert response.status_code == 201, response.text
    booking = response.json()
    assert booking["status"] == "confirmed"

    seats = client.get("/v1/seats", params={"date": "2030-01-15"}).json()["items"]
    desk = next(seat for seat in seats if seat["id"] == DESK_ID)
    room = next(seat for seat in seats if seat["id"] == ROOM_ID)

    assert desk["is_available"] is True
    assert desk["is_fully_booked"] is False
    assert len(desk["busy_intervals"]) == 1
    assert desk["busy_intervals"][0]["starts_at"].startswith("2030-01-15T10:00:00")
    assert room["is_available"] is True
    assert room["is_fully_booked"] is False


def test_seat_is_available_on_another_date(client: TestClient) -> None:
    headers = _auth_headers(client)
    assert _book(client, headers, DESK_ID, "2030-01-15", "10:00", "11:00").status_code == 201

    seats = client.get("/v1/seats", params={"date": "2030-01-16"}).json()["items"]
    desk = next(seat for seat in seats if seat["id"] == DESK_ID)
    assert desk["is_available"] is True
    assert desk["is_fully_booked"] is False
    assert desk["busy_intervals"] == []


def test_same_day_another_time_can_be_booked(client: TestClient) -> None:
    headers = _auth_headers(client)
    assert _book(client, headers, DESK_ID, "2030-01-15", "10:00", "12:00").status_code == 201
    assert _book(client, headers, DESK_ID, "2030-01-15", "13:00", "14:00").status_code == 201

    seats = client.get("/v1/seats", params={"date": "2030-01-15"}).json()["items"]
    desk = next(seat for seat in seats if seat["id"] == DESK_ID)
    assert desk["is_available"] is True
    assert desk["is_fully_booked"] is False
    assert len(desk["busy_intervals"]) == 2


def test_fully_booked_day_is_unavailable(client: TestClient) -> None:
    headers = _auth_headers(client)
    assert _book(client, headers, DESK_ID, "2030-01-15", "08:00", "16:00").status_code == 201
    assert _book(client, headers, DESK_ID, "2030-01-15", "16:00", "22:00").status_code == 201

    seats = client.get("/v1/seats", params={"date": "2030-01-15"}).json()["items"]
    desk = next(seat for seat in seats if seat["id"] == DESK_ID)
    assert desk["is_available"] is False
    assert desk["is_fully_booked"] is True


def test_overlapping_booking_is_rejected(client: TestClient) -> None:
    headers = _auth_headers(client)
    assert _book(client, headers, DESK_ID, "2030-01-15", "10:00", "12:00").status_code == 201

    response = _book(client, headers, DESK_ID, "2030-01-15", "11:00", "13:00")
    assert response.status_code == 409


def test_unknown_seat_is_rejected(client: TestClient) -> None:
    headers = _auth_headers(client)
    response = _book(
        client,
        headers,
        "33333333-3333-3333-3333-333333333333",
        "2030-01-15",
        "10:00",
        "11:00",
    )
    assert response.status_code == 404


def test_meeting_room_has_three_hour_limit(client: TestClient) -> None:
    headers = _auth_headers(client)
    response = _book(client, headers, ROOM_ID, "2030-01-15", "09:00", "14:00")
    assert response.status_code == 422
    assert "длинная" in response.json()["detail"]


def test_booking_requires_timezone_offset(client: TestClient) -> None:
    headers = _auth_headers(client)
    response = client.post(
        "/v1/bookings",
        headers=headers,
        json={
            "seat_id": DESK_ID,
            "starts_at": "2030-01-15T10:00:00",
            "ends_at": "2030-01-15T11:00:00",
        },
    )
    assert response.status_code == 422
    assert "часовой пояс" in response.json()["detail"]
