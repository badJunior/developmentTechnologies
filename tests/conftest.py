from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from booking.api.dependencies import get_event_bus
from booking.app import create_app
from booking.config import Settings

TEST_DATABASE_URL = "postgresql://test:test@localhost:5432/test"


class _NoopEventBus:
    async def publish(self, event) -> None:
        return None


@pytest.fixture
def settings() -> Settings:
    return Settings(
        environment="test",
        log_level="warning",
        app_version="0.0.0-test",
        database_url=TEST_DATABASE_URL,
        jwt_secret="test-secret-0123456789-0123456789-abcdef",
        broker_url="amqp://guest:guest@localhost:5672/",
        cache_url="redis://localhost:6379/0",
    )


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    app = create_app(settings=settings)
    app.dependency_overrides[get_event_bus] = lambda: _NoopEventBus()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def _clean_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for name in Settings.model_fields:
        monkeypatch.delenv(name.upper(), raising=False)
    monkeypatch.chdir(tmp_path)


@pytest.fixture(autouse=True)
def _reset_repositories() -> Iterator[None]:
    from booking.api.dependencies import _repo, _users

    _repo.clear()
    _users.clear()
    yield
    _repo.clear()
    _users.clear()
