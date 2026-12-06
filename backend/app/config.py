"""Application settings loaded from environment variables or ``backend/.env``."""
from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: Literal["development", "production", "test"] = "development"
    gemini_api_key: SecretStr = SecretStr("")
    gemini_model: str = "gemini-3.6-flash"
    fallback_model: str = "gemini-3.5-flash-lite"
    cors_origins: str = "http://localhost:5173"
    request_timeout_seconds: int = Field(default=45, ge=5, le=180)
    overall_timeout_seconds: int = Field(default=120, ge=10, le=600)
    max_query_length: int = Field(default=4000, ge=100, le=12000)
    max_request_bytes: int = Field(default=65536, ge=1024, le=1048576)
    rate_limit_per_minute: int = Field(default=30, ge=1, le=10000)
    cache_ttl_seconds: int = Field(default=600, ge=0, le=86400)
    cache_max_entries: int = Field(default=256, ge=1, le=10000)
    log_level: str = "INFO"

    @field_validator("gemini_model", "fallback_model")
    @classmethod
    def clean_model_name(cls, value: str) -> str:
        return value.strip()

    @field_validator("gemini_model")
    @classmethod
    def primary_model_required(cls, value: str) -> str:
        if not value:
            raise ValueError("GEMINI_MODEL must not be empty.")
        return value

    @model_validator(mode="after")
    def reject_wildcard_cors_in_production(self) -> "Settings":
        if self.app_env == "production" and "*" in self.allowed_origins:
            raise ValueError("CORS_ORIGINS must list exact origins in production; '*' is not allowed.")
        return self

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
