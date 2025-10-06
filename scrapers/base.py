"""Scraper abstractions and persistence helpers."""
from __future__ import annotations

import datetime as dt
import hashlib
import logging
from dataclasses import asdict
from typing import Iterable, List

from sqlalchemy.orm import Session

from driverbot.models import Driver, DriverSpec, all_drivers, get_driver_by_brand_model

LOGGER = logging.getLogger(__name__)


class ScraperError(RuntimeError):
    """Raised when a scraper fails to retrieve data."""


class BaseScraper:
    """Base class for driver scrapers."""

    name: str

    def fetch(self) -> Iterable[DriverSpec]:  # pragma: no cover - to be implemented by subclasses
        raise NotImplementedError

    def run(self, session: Session) -> int:
        """Fetch data from the remote source and persist updates."""

        LOGGER.info("Running scraper %s", getattr(self, "name", self.__class__.__name__))
        specs = list(self.fetch())
        updated = 0
        for spec in specs:
            updated += upsert_driver(session, spec)
        LOGGER.info("Scraper %s processed %s rows (updated=%s)", self.__class__.__name__, len(specs), updated)
        return updated


def compute_hash(spec: DriverSpec) -> str:
    """Generate a stable SHA-1 hash for the provided specification."""

    digest = hashlib.sha1()
    for key, value in sorted(asdict(spec).items()):
        digest.update(str(key).encode("utf-8"))
        digest.update(str(value).encode("utf-8"))
    return digest.hexdigest()


def upsert_driver(session: Session, spec: DriverSpec) -> int:
    """Insert or update a driver row if the hash has changed."""

    spec_hash = compute_hash(spec)
    payload = spec.normalized()
    driver = get_driver_by_brand_model(session, payload["brand"], payload["model"])  # type: ignore[index]
    if driver is None:
        driver = Driver(**payload, spec_hash=spec_hash, last_seen=dt.datetime.utcnow())
        session.add(driver)
        LOGGER.debug("Inserted driver %s %s", driver.brand, driver.model)
        return 1

    if driver.spec_hash == spec_hash:
        driver.last_seen = dt.datetime.utcnow()
        LOGGER.debug("No changes for %s %s", driver.brand, driver.model)
        return 0

    for key, value in payload.items():
        setattr(driver, key, value)
    driver.spec_hash = spec_hash
    driver.last_seen = dt.datetime.utcnow()
    LOGGER.debug("Updated driver %s %s", driver.brand, driver.model)
    return 1


def mark_missing(session: Session, seen_brands_models: List[tuple[str, str]]) -> int:
    """Flag drivers that did not appear in the latest scrape."""

    seen = set(seen_brands_models)
    flagged = 0
    for driver in all_drivers(session):
        if (driver.brand, driver.model) not in seen:
            driver.last_seen = min(driver.last_seen, dt.datetime.utcnow() - dt.timedelta(days=1))
            flagged += 1
    return flagged
