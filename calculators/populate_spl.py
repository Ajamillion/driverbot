"""Populate SPL fields for drivers."""
from __future__ import annotations

import logging

from sqlalchemy import select

from driverbot.db import session_scope
from driverbot.models import Driver
from calculators.spl import max_spl_1m

LOGGER = logging.getLogger(__name__)


def update_spl() -> int:
    """Recalculate SPL-related columns for all drivers."""

    count = 0
    with session_scope() as session:
        drivers = session.execute(select(Driver)).scalars().all()
        for driver in drivers:
            if driver.rms_w is None or driver.sens_db is None:
                continue
            driver.max_spl_db = max_spl_1m(driver.rms_w, driver.sens_db)
            driver.max_spl_half_space_db = driver.max_spl_db + 3 if driver.max_spl_db is not None else None
            driver.max_spl_quarter_space_db = driver.max_spl_db + 6 if driver.max_spl_db is not None else None
            count += 1
    LOGGER.info("Updated SPL values for %s drivers", count)
    return count


if __name__ == "__main__":  # pragma: no cover - script entrypoint
    update_spl()
