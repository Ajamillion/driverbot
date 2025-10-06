"""Application configuration utilities."""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    """Runtime configuration loaded from environment variables."""

    database_url: str = os.getenv(
        "DRIVERBOT_DATABASE_URL",
        "sqlite:///./driverbot.db",
    )
    scrape_timeout: int = int(os.getenv("DRIVERBOT_SCRAPE_TIMEOUT", "30"))
    user_agent: str = os.getenv(
        "DRIVERBOT_USER_AGENT",
        "driverbot/1.0 (+https://github.com/driverbot)",
    )


@lru_cache()
def get_settings() -> Settings:
    """Return a cached Settings instance."""

    return Settings()
