"""The seven lower-atmosphere layers of the U.S. Standard Atmosphere, 1976."""

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

AltitudeKind = Literal["geometric", "geopotential"]
AtmosphereValue = float | NDArray[np.float64]

_EARTH_RADIUS_M = 6_356_766.0
_STANDARD_GRAVITY = 9.80665
_GAS_CONSTANT = 8314.32 / 28.9644  # J/(kg K), from the standard's R* and M₀
_HEAT_CAPACITY_RATIO = 1.4

MAX_GEOMETRIC_ALTITUDE_M = 86_000.0
MAX_GEOPOTENTIAL_ALTITUDE_M = (
    _EARTH_RADIUS_M * MAX_GEOMETRIC_ALTITUDE_M
    / (_EARTH_RADIUS_M + MAX_GEOMETRIC_ALTITUDE_M)
)

_LAYER_BASE_M = np.array([0.0, 11_000, 20_000, 32_000, 47_000, 51_000, 71_000])
_LAPSE_RATE = np.array([-6.5, 0.0, 1.0, 2.8, 0.0, -2.8, -2.0]) / 1000

# U.S. Standard Atmosphere 1976, Table 8, geometric-altitude column.
_MOLECULAR_WEIGHT_ALTITUDE_M = np.arange(80_000, 86_001, 500)
_MOLECULAR_WEIGHT_RATIO = [
    1.000000, 0.999996, 0.999989, 0.999971, 0.999941, 0.999909, 0.999870,
    0.999829, 0.999786, 0.999741, 0.999694, 0.999641, 0.999579,
]


@dataclass(frozen=True, slots=True)
class AtmosphereState:
    """Atmospheric properties in SI units at the requested altitude(s)."""

    geometric_altitude_m: AtmosphereValue
    geopotential_altitude_m: AtmosphereValue
    temperature_k: AtmosphereValue
    pressure_pa: AtmosphereValue
    density_kg_m3: AtmosphereValue
    speed_of_sound_m_s: AtmosphereValue


def _pressure_ratio(height_above_base, base_temperature, lapse_rate):
    """Integrate the reciprocal molecular-scale temperature over one layer."""
    scaled_height = height_above_base / base_temperature
    # The zero-lapse limit is the isothermal integral Δh / T_b.
    integral = np.divide(
        np.log1p(lapse_rate * scaled_height),
        lapse_rate,
        out=np.array(scaled_height),
        where=lapse_rate != 0,
    )
    return np.exp(-_STANDARD_GRAVITY / _GAS_CONSTANT * integral)


def _layer_bases():
    """Propagate sea-level conditions to each layer boundary."""
    temperatures = [288.15]
    pressures = [101_325.0]
    for height, lapse_rate in zip(np.diff(_LAYER_BASE_M), _LAPSE_RATE[:-1], strict=True):
        pressure_ratio = _pressure_ratio(height, temperatures[-1], lapse_rate)
        pressures.append(pressures[-1] * pressure_ratio)
        temperatures.append(temperatures[-1] + lapse_rate * height)
    return np.array(temperatures), np.array(pressures)


_BASE_TEMPERATURE_K, _BASE_PRESSURE_PA = _layer_bases()


def isa(altitude_m: ArrayLike, *, altitude_kind: AltitudeKind = "geometric") -> AtmosphereState:
    """Calculate the standard dry atmosphere from sea level to 86 km geometric.

    Specify geometric or geopotential altitude in meters. A scalar returns
    floats, and an array-like input returns NumPy arrays of the same shape.
    Nonfinite, complex, or out-of-range altitudes raise ValueError.
    """
    if altitude_kind not in ("geometric", "geopotential"):
        raise ValueError("altitude_kind must be 'geometric' or 'geopotential'")
    try:
        values = np.asarray(altitude_m)
        if np.iscomplexobj(values):
            raise ValueError
        altitude = values.astype(np.float64, copy=False)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError("altitude must contain real numbers in meters") from error

    limit = (
        MAX_GEOMETRIC_ALTITUDE_M if altitude_kind == "geometric"
        else MAX_GEOPOTENTIAL_ALTITUDE_M
    )
    if not np.all(np.isfinite(altitude) & (altitude >= 0) & (altitude <= limit)):
        raise ValueError(f"{altitude_kind} altitude must be finite and between 0 and {limit:.6f} m")

    if altitude_kind == "geometric":
        geometric = altitude
        geopotential = _EARTH_RADIUS_M * geometric / (_EARTH_RADIUS_M + geometric)
    else:
        geopotential = altitude
        geometric = _EARTH_RADIUS_M * geopotential / (_EARTH_RADIUS_M - geopotential)
        # Keep the inverse conversion inside the supported range after rounding.
        geometric = np.minimum(geometric, MAX_GEOMETRIC_ALTITUDE_M)

    layer = np.searchsorted(_LAYER_BASE_M, geopotential, side="right") - 1
    height_above_base = geopotential - _LAYER_BASE_M[layer]
    base_temperature = _BASE_TEMPERATURE_K[layer]
    lapse_rate = _LAPSE_RATE[layer]
    molecular_temperature = base_temperature + lapse_rate * height_above_base
    pressure = _BASE_PRESSURE_PA[layer] * _pressure_ratio(
        height_above_base, base_temperature, lapse_rate
    )
    molecular_weight_ratio = np.interp(
        geometric, _MOLECULAR_WEIGHT_ALTITUDE_M, _MOLECULAR_WEIGHT_RATIO
    )
    temperature = molecular_temperature * molecular_weight_ratio
    density = pressure / (_GAS_CONSTANT * molecular_temperature)
    speed_of_sound = np.sqrt(_HEAT_CAPACITY_RATIO * _GAS_CONSTANT * molecular_temperature)

    result = (geometric, geopotential, temperature, pressure, density, speed_of_sound)
    if altitude.ndim == 0:
        return AtmosphereState(*(float(value) for value in result))
    return AtmosphereState(*result)
