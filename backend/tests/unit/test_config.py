import pytest
from pydantic import ValidationError

from app.config import Settings


def test_wildcard_cors_is_rejected_in_production():
    with pytest.raises(ValidationError):
        Settings(app_env="production", cors_origins="*", _env_file=None)


def test_cors_origins_are_split_and_trimmed():
    settings = Settings(cors_origins="http://a.test, http://b.test ,", _env_file=None)
    assert settings.allowed_origins == ["http://a.test", "http://b.test"]


def test_api_key_is_not_exposed_in_repr():
    settings = Settings(gemini_api_key="super-secret", _env_file=None)
    assert "super-secret" not in repr(settings)
