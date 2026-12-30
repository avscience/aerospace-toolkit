# ShadowPass

How many eclipses can a satellite survive on a full battery? ShadowPass follows a constant load through repeated sunlit and dark arcs of a circular Earth orbit.

![Battery charge reaches zero during the sixth eclipse. Orange marks unmet demand.](shadowpass.png)

## Try two runs

From the repository root, use [uv](https://docs.astral.sh/uv/) to run the default case and then increase the solar array output by 4 W.

```sh
uv run --locked python -m aerospace_toolkit.shadowpass --plot
uv run --locked python -m aerospace_toolkit.shadowpass --solar 24 --csv history.csv
```

At 500 km and zero beta, the spacecraft spends 35.69 minutes of every 94.47 minutes in shadow. A 14 W load draws 8.33 Wh each eclipse. The default 20 W array leaves just 6 W for charging during sunlight. The 20 Wh battery first empties on orbit six. At 24 W the battery recovers fully each day and serves all eight orbits.

Try adding `--battery 5` to the 24 W case with a new CSV filename. Even a positive energy margin cannot carry the load through the night with only 5 Wh of storage. The CSV records energy discarded at full charge (`spilled_wh`) and demand left unserved at zero charge (`unmet_wh`) for each orbit. Existing files are protected from overwrite.

## Python API

```python
from aerospace_toolkit.shadowpass import simulate

cycles = simulate(altitude_km=500, beta_deg=0, solar_w=20,
                  load_w=14, battery_wh=20, orbits=8)
print(sum(c.unmet_wh for c in cycles))
```

## Model and limits

The model uses a spherical Earth with [mean radius](https://ssd.jpl.nasa.gov/planets/phys_par.html) R = 6371.0084 km and [gravitational parameter](https://ssd.jpl.nasa.gov/astro_par.html) μ = 398600.435507 km³/s². For orbital radius r = R + altitude, the period in seconds is 2π√(r³/μ).

Beta is the signed elevation of the Sun above the orbital plane. The cylindrical shadow vanishes at |β| ≥ asin(R/r). Otherwise the eclipse fraction is acos(√(1 − (R/r)²) / cos β) / π, using radians. During sunlight the battery gains (solar − load) times hours, then loses load times eclipse hours. Storage limits apply after each phase. The first orbit begins at sunrise with a full battery.

Use this for educational comparisons. The Sun direction, array output in sunlight and demand stay fixed. The model omits penumbra, attitude changes, conversion losses, current limits, degradation and orbital perturbations. A shortfall is recorded without simulating shutdown or restart. A successful finite run does not guarantee indefinite operation.
