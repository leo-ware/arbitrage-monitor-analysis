import sys
from pathlib import Path

import pytest

# Ensure the project root is on sys.path so `src/` can be imported in tests
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.database import get_connection_string


def test_get_connection_string_returns_value_when_set(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "POSTGRES_CONNECTION_STRING", "postgresql://user:pass@localhost:5432/db"
    )
    assert get_connection_string() == "postgresql://user:pass@localhost:5432/db"


def test_get_connection_string_raises_when_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("POSTGRES_CONNECTION_STRING", raising=False)

    with pytest.raises(ValueError) as excinfo:
        get_connection_string()

    assert "POSTGRES_CONNECTION_STRING not found" in str(excinfo.value)


def test_get_connection_string_raises_when_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("POSTGRES_CONNECTION_STRING", "")

    with pytest.raises(ValueError) as excinfo:
        get_connection_string()

    assert "POSTGRES_CONNECTION_STRING not found" in str(excinfo.value)
