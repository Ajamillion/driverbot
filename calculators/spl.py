"""Sound pressure level calculations."""
from __future__ import annotations

import math
from typing import Optional

RHO0 = 1.2041  # kg/m^3 at 20°C
C = 343  # m/s speed of sound
PI2 = 2 * math.pi


def reference_efficiency(bl: float, re: float, mms: float, sd_cm2: float) -> float:
    """Calculate reference efficiency eta_0."""

    sd_m2 = sd_cm2 / 10000.0
    return ((RHO0 * C) / (PI2 ** 2)) * ((bl ** 2) / re) * (1 / (mms ** 2)) * (sd_m2 ** 2)


def sensitivity_from_efficiency(eta0: float) -> float:
    """Convert efficiency to 1 W / 1 m sensitivity (dB)."""

    return 10 * math.log10(eta0) + 112.0


def max_spl_1m(rms_w: float, sensitivity_db: float) -> float:
    """Return max SPL at 1 m given RMS power and sensitivity."""

    return 10 * math.log10(rms_w) + sensitivity_db


def displacement_limited_frequency(
    voltage: float,
    re: float,
    sd_cm2: float,
    xmax_mm: float,
) -> Optional[float]:
    """Estimate the frequency where displacement reaches Xmax for a sine wave."""

    if sd_cm2 <= 0 or xmax_mm <= 0 or re <= 0:
        return None
    peak_current = voltage / re
    peak_displacement_m = xmax_mm / 1000.0
    sd_m2 = sd_cm2 / 10000.0
    velocity = peak_current * sd_m2
    if velocity == 0:
        return None
    return velocity / (2 * math.pi * peak_displacement_m)
