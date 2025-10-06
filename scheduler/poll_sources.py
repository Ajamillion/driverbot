"""Poll configured scrapers on an interval."""
from __future__ import annotations

import logging
import time
from typing import Iterable, Type

from driverbot.db import Base, get_engine, session_scope
from scrapers import SCRAPERS
from scrapers.base import BaseScraper

logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)

DEFAULT_INTERVAL = 6 * 60 * 60


def poll(scrapers: Iterable[Type[BaseScraper]] = SCRAPERS, interval: int = DEFAULT_INTERVAL) -> None:
    """Continuously poll sources and update the database."""

    engine = get_engine()
    Base.metadata.create_all(engine)
    while True:
        start = time.time()
        LOGGER.info("Starting poll cycle")
        with session_scope() as session:
            for scraper_cls in scrapers:
                scraper = scraper_cls()
                try:
                    scraper.run(session)
                except Exception as exc:  # pragma: no cover - loop should continue
                    LOGGER.exception("Scraper %s failed: %s", scraper_cls.__name__, exc)
        elapsed = time.time() - start
        LOGGER.info("Poll cycle finished in %.2fs", elapsed)
        sleep_for = max(interval - elapsed, 0)
        if sleep_for > 0:
            LOGGER.info("Sleeping for %.0f seconds", sleep_for)
            time.sleep(sleep_for)


if __name__ == "__main__":  # pragma: no cover - script entrypoint
    poll()
