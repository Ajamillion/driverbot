"""Scraper for loudspeakerdatabase.com."""
from __future__ import annotations

import logging
import re
from typing import Iterable, Optional

import requests
from bs4 import BeautifulSoup

from driverbot.config import get_settings
from driverbot.models import DriverSpec
from scrapers.base import BaseScraper, ScraperError

LOGGER = logging.getLogger(__name__)

_COL_MAP = {
    "brand": {"brand", "manufacturer"},
    "model": {"model", "name"},
    "size": {"size", "diameter"},
    "fs": {"fs", "resonance"},
    "qts": {"qts"},
    "vas": {"vas"},
    "sd": {"sd", "sd (cm2)", "sd(cm2)"},
    "xmax": {"xmax"},
    "sensitivity": {"sens", "sensitivity", "spl"},
    "power": {"power", "rms"},
}


class LoudspeakerDatabaseScraper(BaseScraper):
    """Scrape the large HTML table hosted on loudspeakerdatabase.com."""

    name = "loudspeaker_database"
    url = "https://loudspeakerdatabase.com/products"

    def fetch(self) -> Iterable[DriverSpec]:
        settings = get_settings()
        headers = {"User-Agent": settings.user_agent}
        response = requests.get(self.url, headers=headers, timeout=settings.scrape_timeout)
        if response.status_code >= 400:
            raise ScraperError(f"Failed to fetch {self.url}: {response.status_code}")

        soup = BeautifulSoup(response.text, "html.parser")
        table = soup.find("table")
        if table is None:
            raise ScraperError("Could not locate products table")

        header_cells = [th.get_text(strip=True).lower() for th in table.find_all("th")]
        LOGGER.debug("Detected columns: %s", header_cells)
        rows = table.find("tbody") or table
        for tr in rows.find_all("tr"):
            cells = [td.get_text(strip=True) for td in tr.find_all("td")]
            if not cells or len(cells) != len(header_cells):
                continue
            row = dict(zip(header_cells, cells))
            brand = _extract_text(row, _COL_MAP["brand"])
            model = _extract_text(row, _COL_MAP["model"])
            if not brand or not model:
                continue
            yield DriverSpec(
                brand=brand,
                model=model,
                size_in=_parse_float(_extract_text(row, _COL_MAP["size"])),
                fs=_parse_float(_extract_text(row, _COL_MAP["fs"])),
                qts=_parse_float(_extract_text(row, _COL_MAP["qts"])),
                vas=_parse_float(_extract_text(row, _COL_MAP["vas"])),
                sd_cm2=_parse_float(_extract_text(row, _COL_MAP["sd"])),
                xmax_mm=_parse_float(_extract_text(row, _COL_MAP["xmax"])),
                sens_db=_parse_float(_extract_text(row, _COL_MAP["sensitivity"])),
                rms_w=_parse_power(_extract_text(row, _COL_MAP["power"])),
            )


def _extract_text(row: dict[str, str], keys: set[str]) -> Optional[str]:
    for key in keys:
        if key in row and row[key]:
            return row[key]
    return None


def _parse_float(value: Optional[str]) -> Optional[float]:
    if not value:
        return None
    match = re.search(r"-?\d+(?:\.\d+)?", value.replace(",", "."))
    if not match:
        return None
    try:
        return float(match.group(0))
    except ValueError:  # pragma: no cover - defensive
        return None


def _parse_power(value: Optional[str]) -> Optional[float]:
    number = _parse_float(value)
    if number is None:
        return None
    if value and "kw" in value.lower():
        return number * 1000.0
    return number


__all__ = ["LoudspeakerDatabaseScraper"]
