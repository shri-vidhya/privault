import pytest
from pydantic import ValidationError

from privault.config import Settings


def test_defaults_point_at_local_ollama_and_safe_sql_limits():
    settings = Settings(_env_file=None)

    assert settings.llm_base_url.startswith("http://localhost")
    assert settings.llm_model == "qwen2.5:7b"
    assert settings.embed_model == "nomic-embed-text"
    assert settings.sql_max_attempts == 3
    assert settings.sql_timeout_seconds == 5
    assert settings.sql_max_rows == 1000


def test_environment_variables_override_defaults(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "qwen2.5:14b")
    monkeypatch.setenv("SQL_MAX_ROWS", "50")

    settings = Settings(_env_file=None)

    assert settings.llm_model == "qwen2.5:14b"
    assert settings.sql_max_rows == 50


def test_settings_are_immutable():
    settings = Settings(_env_file=None)

    with pytest.raises(ValidationError):
        settings.sql_max_rows = 5


def test_rejects_non_positive_sql_limits(monkeypatch):
    monkeypatch.setenv("SQL_MAX_ATTEMPTS", "0")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)
