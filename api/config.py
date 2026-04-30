"""API settings (12-factor via pydantic-settings)."""
from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="KEO_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: Literal["dev", "staging", "prod"] = "dev"
    log_level: str = "INFO"

    duckdb_path: Path = Path("data/keo.duckdb")
    database_url: str | None = None  # PostgreSQL DSN, optional

    api_host: str = "0.0.0.0"  # noqa: S104  bind to all interfaces inside container
    api_port: int = 8000

    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "https://knowledge-elasticity.org",
            "https://www.knowledge-elasticity.org",
            "https://staging.knowledge-elasticity.org",
        ],
    )

    # Rate limit for the public API per slowapi.
    rate_limit_per_minute: int = 100
    rate_limit_per_hour: int = 1000

    public_data_provenance_banner: bool = True
