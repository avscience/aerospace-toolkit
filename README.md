# Aerospace Toolkit

A Python project for aerospace engineering and scientific computing, maintained by AVScience.

## Standard atmosphere calculator

Calculate temperature, pressure, density, and speed of sound from sea level to 86 km geometric altitude. The model implements the lower layers of the U.S. Standard Atmosphere, 1976.

```text
uv run --locked python -m aerospace_toolkit 10000
uv run --locked python -m aerospace_toolkit 10000 --plot
```

The interactive plot links all four profiles to an altitude slider. See the [standard atmosphere guide](docs/standard-atmosphere.md) for the Python API, altitude conventions, and validation references.

## ShadowPass

Simulate a satellite battery through repeated eclipses. Compare solar array power and usable storage, plot charge over time and export a per-orbit CSV.

```text
uv run --locked python -m aerospace_toolkit.shadowpass --plot
```

See the [ShadowPass guide](docs/shadowpass.md) for a worked example, Python API and model assumptions.

## Development

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run these commands from the repository root.

```text
uv sync --locked
uv run --locked python -m pytest
```

The project uses Python 3.13 and a local `.venv` with NumPy, SciPy, Matplotlib, and Pytest. In VS Code, open the repository folder and install the recommended Python extension to use the project environment and discover tests.

If Windows Application Control blocks uv's virtual environment launcher, run `python -m venv --without-pip .venv` with an installed Python 3.13 interpreter, then rerun `uv sync --locked`.

## Roadmap

Planned modules include aerodynamics, flight mechanics, orbital mechanics, aerospace unit conversions, and engineering visualizations.

## License

[MIT](LICENSE)
