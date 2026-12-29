from dataclasses import fields

import numpy as np
import pytest

from aerospace_toolkit.isa import (
    MAX_GEOMETRIC_ALTITUDE_M,
    MAX_GEOPOTENTIAL_ALTITUDE_M,
    AtmosphereState,
    isa,
)


@pytest.mark.parametrize(
    "altitude, temperature, pressure, density, sound_speed",
    [
        (0, 288.150, 101_325, 1.2250, 340.29),
        (10_000, 223.252, 2.6500e4, 4.1351e-1, 299.53),
        (15_000, 216.650, 1.2112e4, 1.9476e-1, 295.07),
        (30_000, 226.509, 1.1970e3, 1.8410e-2, 301.71),
        (40_000, 250.350, 2.8714e2, 3.9957e-3, 317.19),
        (50_000, 270.650, 7.9779e1, 1.0269e-3, 329.80),
        (60_000, 247.021, 2.1959e1, 3.0968e-4, 315.07),
        (70_000, 219.585, 5.2209, 8.2829e-5, 297.06),
        (80_000, 198.639, 1.0525, 1.8458e-5, 282.54),
        (85_000, 188.835, 4.4568e-1, 8.2195e-6, 275.52),
    ],
)
def test_geometric_altitude_against_published_tables(
    altitude, temperature, pressure, density, sound_speed
):
    # PDAS Table 1. Sea-level pressure and the 85 km kinetic-temperature
    # correction use U.S. Standard Atmosphere 1976, Tables 2 and 8.
    state = isa(altitude)
    assert state.temperature_k == pytest.approx(temperature, abs=0.001)
    assert state.pressure_pa == pytest.approx(pressure, rel=5e-5)
    assert state.density_kg_m3 == pytest.approx(density, rel=5e-5)
    assert state.speed_of_sound_m_s == pytest.approx(sound_speed, abs=0.005)


@pytest.mark.parametrize(
    "height, temperature, pressure",
    [
        (11_000, 216.65, 22_632.06),
        (20_000, 216.65, 5_474.89),
        (32_000, 228.65, 868.02),
        (47_000, 270.65, 110.91),
        (51_000, 270.65, 66.94),
        (71_000, 214.65, 3.96),
    ],
)
def test_geopotential_layer_boundaries(height, temperature, pressure):
    # NASA/TM-2005-213659, Table A1, rounded to 0.01 Pa.
    nearby = isa([height - 0.01, height, height + 0.01], altitude_kind="geopotential")
    assert nearby.temperature_k == pytest.approx([temperature] * 3, abs=0.0001)
    assert nearby.pressure_pa[1] == pytest.approx(pressure, abs=0.005)
    assert np.all(np.diff(nearby.pressure_pa) < 0)
    np.testing.assert_allclose(nearby.pressure_pa, nearby.pressure_pa[1], rtol=2e-6)


def test_model_ceiling_and_coordinate_conversion():
    geometric = isa(MAX_GEOMETRIC_ALTITUDE_M)
    geopotential = isa(MAX_GEOPOTENTIAL_ALTITUDE_M, altitude_kind="geopotential")
    assert geometric.geopotential_altitude_m == pytest.approx(84_852.0, abs=0.05)
    assert geometric.temperature_k == pytest.approx(186.8673, abs=0.001)
    assert geopotential.geometric_altitude_m == 86_000
    assert isa(geopotential.geometric_altitude_m) == geometric
    assert isa(80_000).geopotential_altitude_m == pytest.approx(79_005.7, abs=0.05)


def test_vectorized_properties_preserve_shape_and_match_scalars():
    altitude = np.array([[20_000, 0], [86_000, 33_333]])
    result = isa(altitude)
    for field in fields(AtmosphereState):
        actual = getattr(result, field.name)
        assert isinstance(actual, np.ndarray)
        assert actual.shape == altitude.shape
        for index in np.ndindex(altitude.shape):
            scalar = getattr(isa(altitude[index]), field.name)
            assert isinstance(scalar, float)
            assert actual[index] == pytest.approx(scalar)

    assert isa(np.empty((0, 2))).temperature_k.shape == (0, 2)
    assert isinstance(isa(np.array(1_000)).temperature_k, float)


def test_all_layers_have_finite_positive_properties_and_decreasing_pressure():
    state = isa(np.linspace(0, MAX_GEOMETRIC_ALTITUDE_M, 1001))
    for values in (state.temperature_k, state.pressure_pa, state.density_kg_m3, state.speed_of_sound_m_s):
        assert np.all(np.isfinite(values) & (values > 0))
    assert np.all(np.diff(state.pressure_pa) < 0)


@pytest.mark.parametrize("altitude", [-0.1, 86_001, np.inf, -np.inf, np.nan, [0, np.nan], 0j, "bad"])
def test_invalid_altitude_is_rejected(altitude):
    with pytest.raises(ValueError, match="altitude"):
        isa(altitude)


def test_invalid_coordinate_or_geopotential_range_is_rejected():
    with pytest.raises(ValueError, match="altitude_kind"):
        isa(0, altitude_kind="pressure")
    with pytest.raises(ValueError, match="geopotential altitude"):
        isa(86_000, altitude_kind="geopotential")
