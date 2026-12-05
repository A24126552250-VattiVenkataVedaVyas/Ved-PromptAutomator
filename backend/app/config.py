from functools import lru_cache
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    fallback_model: str = "gemini-3.5-flash-lite"
    cors_origins: str = "http://localhost:5173"
    request_timeout_seconds: int = Field(default=45, ge=5, le=180)
    max_query_length: int = Field(default=4000, ge=100, le=12000)
    log_level: str = "INFO"

    @field_validator("gemini_model", "fallback_model")
    @classmethod
    def clean_model_name(cls, value: str) -> str:
        return value.strip()

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
