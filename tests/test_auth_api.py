from fastapi.testclient import TestClient


def _register(client: TestClient, email: str = "user@example.com") -> dict:
    response = client.post(
        "/v1/auth/register",
        json={"name": "Test User", "email": email, "password": "secret123"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_register_returns_tokens_and_user(client: TestClient) -> None:
    payload = _register(client)
    assert payload["token_type"] == "bearer"
    assert payload["expires_in"] == 15 * 60
    assert payload["user"]["email"] == "user@example.com"
    assert payload["user"]["name"] == "Test User"


def test_registered_user_can_open_profile(client: TestClient) -> None:
    payload = _register(client)
    response = client.get(
        "/v1/auth/me",
        headers={"Authorization": f"Bearer {payload['access_token']}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"


def test_duplicate_email_is_rejected(client: TestClient) -> None:
    _register(client)
    response = client.post(
        "/v1/auth/register",
        json={"name": "Other", "email": "USER@example.com", "password": "secret123"},
    )
    assert response.status_code == 409


def test_login_with_wrong_password_is_rejected(client: TestClient) -> None:
    _register(client)
    response = client.post(
        "/v1/auth/token",
        json={"email": "user@example.com", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_login_returns_new_tokens(client: TestClient) -> None:
    _register(client)
    response = client.post(
        "/v1/auth/token",
        json={"email": "user@example.com", "password": "secret123"},
    )
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_refresh_returns_working_access_token(client: TestClient) -> None:
    payload = _register(client)
    response = client.post(
        "/v1/auth/refresh",
        json={"refresh_token": payload["refresh_token"]},
    )
    assert response.status_code == 200
    refreshed = response.json()
    profile = client.get(
        "/v1/auth/me",
        headers={"Authorization": f"Bearer {refreshed['access_token']}"},
    )
    assert profile.status_code == 200


def test_profile_requires_token(client: TestClient) -> None:
    assert client.get("/v1/auth/me").status_code == 401
