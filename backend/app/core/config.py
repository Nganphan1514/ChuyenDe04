"""Application settings loaded from environment variables (.env)."""
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SleepAlert API"
    app_env: str = "development"
    log_level: str = "INFO"

    # Default falls back to local SQLite only if DATABASE_URL is not provided in dev/test;
    # production and Docker always supply PostgreSQL DATABASE_URL via .env.
    database_url: str = "sqlite:///./storage/sleepalert_dev.sqlite3"

    jwt_secret_key: str = "dev-only-change-me-in-env-at-least-32-bytes"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    snapshot_storage_dir: str = "storage/snapshots"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def snapshot_dir_path(self) -> Path:
        path = Path(self.snapshot_storage_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

    def validate_production_secrets(self) -> None:
        """Fail fast if production mode is started with the default development JWT secret."""
        if self.app_env.lower() == "production" and (
            "dev-only" in self.jwt_secret_key or len(self.jwt_secret_key) < 32
        ):
            raise RuntimeError("JWT_SECRET_KEY must be set to a strong >=32-char secret in production")


@lru_cache
def get_settings() -> Settings:
    return Settings()
