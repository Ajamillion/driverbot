"""Driver scraping entrypoints."""
from scrapers.loudspeaker_database import LoudspeakerDatabaseScraper

SCRAPERS = [LoudspeakerDatabaseScraper]

__all__ = ["SCRAPERS", "LoudspeakerDatabaseScraper"]
