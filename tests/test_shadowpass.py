import csv
import math

import matplotlib
import pytest

from aerospace_toolkit.shadowpass import EARTH_KM, durations, main, simulate


def test_equatorial_sun_geometry():
    # At two Earth radii the apparent half angle is 30 degrees.
    day, night = durations(EARTH_KM, 0)
    assert day == pytest.approx(5 * night)
    assert sum(durations(500, 0)) == pytest.approx(94.47, abs=0.01)
    assert durations(500, -25) == durations(500, 25)


@pytest.mark.parametrize("beta", [31, -90, 90])
def test_continuous_sun(beta):
    assert durations(EARTH_KM, beta)[1] == 0
    assert simulate(beta_deg=beta, altitude_km=EARTH_KM)[-1].end_wh == 20


@pytest.mark.parametrize("capacity,remaining,missing", [(5, 1, 0), (2, 0, 2)])
def test_balanced_energy_can_still_fail(capacity, remaining, missing):
    # Choose powers to supply 4 Wh surplus by day and draw 4 Wh at night.
    day, night = durations(500, 0)
    load = 240 / night
    row = simulate(load_w=load, solar_w=load + 240 / day, battery_wh=capacity)[0]
    assert row.spilled_wh == pytest.approx(4)
    assert row.end_wh == pytest.approx(remaining)
    assert row.unmet_wh == pytest.approx(missing)


@pytest.mark.parametrize("solar", [0, 10, 20, 50])
def test_conservation(solar):
    previous = 20
    for row in simulate(solar_w=solar):
        assert row.start_wh == previous
        assert 0 <= row.end_wh <= row.sunset_wh <= 20
        generated = row.sunlight_min * solar / 60
        demand = (row.sunlight_min + row.eclipse_min) * 14 / 60
        assert previous + generated + row.unmet_wh == pytest.approx(
            row.end_wh + demand + row.spilled_wh
        )
        previous = row.end_wh


@pytest.mark.parametrize("kwargs", [
    dict(altitude_km=0), dict(beta_deg=91), dict(load_w=-1),
    dict(orbits=0), dict(solar_w=math.nan), dict(battery_wh=math.inf),
])
def test_invalid_inputs(kwargs):
    with pytest.raises(ValueError):
        simulate(**kwargs)


def test_export(tmp_path, capsys):
    path = tmp_path / "history.csv"
    main(["--csv", str(path)])
    assert "First shortfall on orbit 6" in capsys.readouterr().out
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 8
    assert float(rows[5]["unmet_wh"]) > 0
    with pytest.raises(SystemExit):
        main(["--csv", str(path)])


def test_plot():
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from aerospace_toolkit.shadowpass_plot import plot

    fig = plot(simulate(), 20, 14)
    fig.canvas.draw()
    assert min(fig.axes[0].lines[0].get_ydata()) == 0
    plt.close(fig)
