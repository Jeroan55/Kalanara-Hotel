"""Application settings, read from environment variables.

File: backend/app/core/config.py

Docker Compose passes the values from the project's `.env` file into the
container as environment variables. Pydantic validates them on startup, so a
missing or malformed setting stops the app immediately with a clear error,
instead of failing later in the middle of a request.
"""
from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

# Placeholder values from .env.example that must never reach production
_UNSAFE_SECRETS = {"change-me", "change-me-to-a-long-random-string", ""}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # Used only when running outside Docker; missing files are ignored
        env_file=("../.env", ".env"),
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = "development"

    postgres_host: str = "db"
    postgres_port: int = 5432
    postgres_db: str
    postgres_user: str
    # SecretStr hides the value in logs and error messages ("**********")
    postgres_password: SecretStr

    api_secret_key: SecretStr
    access_token_expire_minutes: int = 60

    # "Today" for booking rules is the hotel's date, not the server's (often UTC)
    hotel_timezone: str = "Asia/Jakarta"
    # Browser origins allowed to call the API in development. In production the
    # site and API share one domain, so no cross-origin access is needed.
    # 8080 = website prototype, 8081 = staff dashboard, 8888 = WordPress
    cors_origins: list[str] = [
        "http://localhost:8080", "http://127.0.0.1:8080",
        "http://localhost:8081", "http://127.0.0.1:8081",
        "http://localhost:8888",  # WordPress (Phase 6)
    ]

    @model_validator(mode="after")
    def _refuse_placeholder_secrets_in_production(self) -> "Settings":
        if self.app_env == "production":
            for name in ("postgres_password", "api_secret_key"):
                value = getattr(self, name).get_secret_value()
                if value in _UNSAFE_SECRETS or len(value) < 16:
                    raise ValueError(f"{name.upper()} must be a strong, unique value in production")
        return self

    @property
    def database_url(self) -> URL:
        # URL.create escapes special characters in the password safely,
        # which plain string formatting ("postgresql://user:pa@ss...") does not.
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """Create the settings once and reuse them (environment variables don't change at runtime)."""
    return Settings()
