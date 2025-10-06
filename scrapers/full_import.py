"""Run all scrapers once and persist data."""
from __future__ import annotations

import logging

from driverbot.db import Base, get_engine, session_scope
from scrapers import SCRAPERS
from scrapers.base import BaseScraper

logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)


def run() -> None:
    """Initialize the database and execute every scraper once."""

    engine = get_engine()
    Base.metadata.create_all(engine)
    with session_scope() as session:
        for scraper_cls in SCRAPERS:
            scraper: BaseScraper = scraper_cls()
            try:
                scraper.run(session)
            except Exception as exc:  # pragma: no cover - logging only
                LOGGER.exception("Scraper %s failed: %s", scraper_cls.__name__, exc)


if __name__ == "__main__":  # pragma: no cover - script entrypoint
    run()
