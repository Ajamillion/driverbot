"""Database models for driver specifications."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Dict, Iterable, Optional

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    UniqueConstraint,
    select,
)
from sqlalchemy.orm import Session

from driverbot.db import Base


class Driver(Base):
    """Normalized loudspeaker driver specification."""

    __tablename__ = "drivers"
    __table_args__ = (
        UniqueConstraint("brand", "model", name="uq_driver_brand_model"),
    )

    id = Column(Integer, primary_key=True)
    brand = Column(String(128), nullable=False)
    model = Column(String(128), nullable=False)
    size_in = Column(Float, nullable=True)
    fs = Column(Float, nullable=True)
    qts = Column(Float, nullable=True)
    vas = Column(Float, nullable=True)
    sd_cm2 = Column(Float, nullable=True)
    xmax_mm = Column(Float, nullable=True)
    sens_db = Column(Float, nullable=True)
    rms_w = Column(Float, nullable=True)
    max_spl_db = Column(Float, nullable=True)
    max_spl_half_space_db = Column(Float, nullable=True)
    max_spl_quarter_space_db = Column(Float, nullable=True)
    spec_hash = Column(String(40), nullable=False)
    last_seen = Column(DateTime, default=dt.datetime.utcnow, nullable=False)

    @property
    def vd_cm3(self) -> Optional[float]:
        """Return the displacement volume derived from Sd and Xmax."""

        if self.sd_cm2 is None or self.xmax_mm is None:
            return None
        return (self.sd_cm2 * self.xmax_mm) / 10.0


@dataclass
class DriverSpec:
    """Serializable spec used by scrapers to upsert records."""

    brand: str
    model: str
    size_in: Optional[float] = None
    fs: Optional[float] = None
    qts: Optional[float] = None
    vas: Optional[float] = None
    sd_cm2: Optional[float] = None
    xmax_mm: Optional[float] = None
    sens_db: Optional[float] = None
    rms_w: Optional[float] = None
    extra: Optional[Dict[str, str]] = None

    def normalized(self) -> Dict[str, Optional[float]]:
        """Return a mapping usable for database persistence."""

        return {
            "brand": self.brand.strip(),
            "model": self.model.strip(),
            "size_in": self.size_in,
            "fs": self.fs,
            "qts": self.qts,
            "vas": self.vas,
            "sd_cm2": self.sd_cm2,
            "xmax_mm": self.xmax_mm,
            "sens_db": self.sens_db,
            "rms_w": self.rms_w,
        }


def get_driver_by_brand_model(session: Session, brand: str, model: str) -> Optional[Driver]:
    """Fetch a driver row by brand and model."""

    stmt = select(Driver).where(Driver.brand == brand, Driver.model == model)
    return session.execute(stmt).scalar_one_or_none()


def all_drivers(session: Session) -> Iterable[Driver]:
    """Return an iterator over all drivers."""

    stmt = select(Driver)
    return (row[0] for row in session.execute(stmt))
