import pytest
from pydantic import ValidationError

from booking.config import Settings

REQUIRED = {
    "database_url": "postgresql://test:test@localhost:5432/test",
    "jwt_secret": "test-secret-0123456789-0123456789-abcdef",
    "broker_url": "amqp://guest:guest@localhost:5672/",
    "cache_url": "redis://localhost:6379/0",
}


def test_port_is_parsed_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for key, value in REQUIRED.items():
        monkeypatch.setenv(key.upper(), value)
    monkeypatch.setenv("PORT", "8081")

    assert Settings().port == 8081


@pytest.mark.parametrize("raw", ["abc", "-1", "0", "70000", ""])
def test_invalid_port_is_rejected(monkeypatch: pytest.MonkeyPatch, raw: str) -> None:
    for key, value in REQUIRED.items():
        monkeypatch.setenv(key.upper(), value)
    monkeypatch.setenv("PORT", raw)

    with pytest.raises(ValidationError):
        Settings()


def test_missing_required_setting_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
