"""Pydantic schemas for API responses."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DriverOut(BaseModel):
    id: int
    brand: str
    model: str
    size_in: Optional[float]
    fs: Optional[float]
    qts: Optional[float]
    vas: Optional[float]
    sd_cm2: Optional[float]
    xmax_mm: Optional[float]
    sens_db: Optional[float]
    rms_w: Optional[float]
    max_spl_db: Optional[float]
    max_spl_half_space_db: Optional[float]
    max_spl_quarter_space_db: Optional[float]
    last_seen: datetime
    vd_cm3: Optional[float]

    class Config:
        orm_mode = True


class DriverList(BaseModel):
    items: list[DriverOut]
    total: int
