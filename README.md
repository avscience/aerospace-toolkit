# Aerospace Toolkit

A Python project for aerospace engineering and scientific computing, maintained by AVScience.

## Development

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run these commands from the repository root.

```text
uv sync --locked
uv run --locked python -m pytest
```

The project uses Python 3.13 and a local `.venv` with NumPy, SciPy, Matplotlib, and Pytest. In VS Code, open the repository folder and install the recommended Python extension to use the project environment and discover tests.

If Windows Application Control blocks uv's virtual environment launcher, run `python -m venv --without-pip .venv` with an installed Python 3.13 interpreter, then rerun `uv sync --locked`.

## Roadmap

The first milestone is an International Standard Atmosphere calculator benchmarked against published reference values, with documented units, a supported altitude range, and interactive plots.

Later modules will cover aerodynamics, flight mechanics, orbital mechanics, aerospace unit conversions, and engineering visualizations.

## License

[MIT](LICENSE)
