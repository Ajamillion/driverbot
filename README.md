# DriverBot

DriverBot is a self-updating catalogue of loudspeaker drivers. It periodically scrapes
community-maintained databases, normalises the results into a relational schema, and exposes
calculated maximum SPL figures through both an API and CSV export.

## Features

- Scrape [loudspeakerdatabase.com](https://loudspeakerdatabase.com/products) into a normalised
  Postgres (or SQLite for development) table.
- Track hashes of each product row to avoid unnecessary updates.
- Compute theoretical maximum SPL values for free-, half-, and quarter-space.
- Expose the data through a FastAPI service with filtering helpers.
- Provide command-line utilities for one-shot imports and 6-hour polling loops.

## Getting started

```bash
git clone https://github.com/<you>/driverbot
cd driverbot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m scrapers.full_import      # first-time bootstrap
python -m calculators.populate_spl  # compute SPL values
uvicorn api.main:app --reload       # browse http://localhost:8000/docs
```

The default database URL is an on-disk SQLite file (`driverbot.db`). Provide the
`DRIVERBOT_DATABASE_URL` environment variable to connect to Postgres instead, for example:

```bash
export DRIVERBOT_DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/driverbot
```

## Continuous mode

A lightweight scheduler is available for cron-style polling. It runs every six hours by default
and can be deployed on a small VPS or GitHub Actions runner.

```bash
python -m scheduler.poll_sources
```

## Configuration

Environment variable | Default | Description
---------------------|---------|------------
`DRIVERBOT_DATABASE_URL` | `sqlite:///./driverbot.db` | SQLAlchemy connection string.
`DRIVERBOT_SCRAPE_TIMEOUT` | `30` | HTTP timeout for scraper requests (seconds).
`DRIVERBOT_USER_AGENT` | `driverbot/1.0 (+https://github.com/driverbot)` | User agent string.

## API overview

The FastAPI service exposes the following endpoints:

- `GET /drivers` – list drivers with optional `brand` substring filter and `min_spl` threshold.
- `GET /drivers/{id}` – fetch a single driver entry.
- `GET /maxspl` – compute SPL for arbitrary power levels, optionally referencing a stored driver.

Interactive documentation is available at `http://localhost:8000/docs` when running locally.

## Data sources

The scraping pipeline currently supports loudspeakerdatabase.com. Additional scrapers (e.g.
data-bass.com or manufacturer APIs) can be added by extending `SCRAPERS` in `scrapers/__init__.py`
and implementing a subclass of `BaseScraper`.

## License

MIT
