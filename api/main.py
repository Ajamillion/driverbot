"""FastAPI application exposing driver data."""
from __future__ import annotations

import logging
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.schemas import DriverList, DriverOut
from driverbot.db import Base, SessionLocal, get_engine
from driverbot.models import Driver

LOGGER = logging.getLogger(__name__)

app = FastAPI(title="DriverBot API", version="1.0.0")


def get_session():  # pragma: no cover - FastAPI dependency
    engine = get_engine()
    Base.metadata.create_all(engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@app.get("/drivers", response_model=DriverList)
def list_drivers(
    brand: Optional[str] = Query(None, description="Filter by brand"),
    min_spl: Optional[float] = Query(None, description="Minimum max SPL (dB @ 1 m)"),
    session: Session = Depends(get_session),
):
    """Return the list of drivers with optional filtering."""

    stmt = select(Driver)
    if brand:
        stmt = stmt.where(Driver.brand.ilike(f"%{brand}%"))
    if min_spl is not None:
        stmt = stmt.where(Driver.max_spl_half_space_db >= min_spl)
    results = session.execute(stmt).scalars().all()
    items = [DriverOut.from_orm(driver) for driver in results]
    return DriverList(items=items, total=len(items))


@app.get("/drivers/{driver_id}", response_model=DriverOut)
def get_driver(driver_id: int, session: Session = Depends(get_session)):
    """Retrieve a single driver by its primary key."""

    driver = session.get(Driver, driver_id)
    if driver is None:
        raise HTTPException(status_code=404, detail="Driver not found")
    return DriverOut.from_orm(driver)


@app.get("/maxspl")
def max_spl(
    power_w: float = Query(..., gt=0, description="Input power in watts"),
    driver_id: Optional[int] = Query(None, description="Driver ID to use stored sensitivity"),
    sensitivity_db: Optional[float] = Query(None, description="Provide sensitivity if driver not specified"),
    session: Session = Depends(get_session),
):
    """Calculate maximum SPL using stored sensitivity values."""

    from calculators.spl import max_spl_1m

    if driver_id is not None:
        driver = session.get(Driver, driver_id)
        if driver is None or driver.sens_db is None:
            raise HTTPException(status_code=404, detail="Driver not found or missing sensitivity")
        sensitivity_db = driver.sens_db
    if sensitivity_db is None:
        raise HTTPException(status_code=400, detail="Sensitivity must be provided")
    base = max_spl_1m(power_w, sensitivity_db)
    return {
        "max_spl_db": base,
        "max_spl_half_space_db": base + 3,
        "max_spl_quarter_space_db": base + 6,
    }
