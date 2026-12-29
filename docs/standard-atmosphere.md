# Standard atmosphere

The calculator implements the seven lower layers of the U.S. Standard Atmosphere, 1976. Its inputs span sea level through 86 km geometric altitude, or approximately 84.852 km geopotential altitude. Below-sea-level and higher altitudes are outside the implemented range.

## Calculate at one altitude

```text
uv run --locked python -m aerospace_toolkit 10000
uv run --locked python -m aerospace_toolkit 11000 --geopotential
```

Both commands take meters. At 10,000 m geometric, the model gives approximately 223.252 K, 26,499.9 Pa, 0.413510 kg/m³, and 299.532 m/s.

Geometric altitude is physical height above the model's sea-level reference. Geopotential altitude expresses the change in gravitational potential as an equivalent height under standard gravity. The layer boundaries use geopotential altitude. For example, 11,000 m geopotential corresponds to approximately 11,019 m geometric.

## Explore the profiles

```text
uv run --locked python -m aerospace_toolkit 10000 --plot
```

Drag the slider or click its track to move the cursor across all four profiles. Each panel shows the corresponding value at the selected altitude. Pressure and density use logarithmic vertical scales. The slider and horizontal axis use kilometers and follow the same altitude coordinate as the command. A desktop Matplotlib backend such as TkAgg or QtAgg provides the interactive window.

## Use the Python API

```python
from aerospace_toolkit.isa import isa

point = isa(10_000)
print(point.temperature_k, point.pressure_pa)

profile = isa([0, 11_000, 20_000], altitude_kind="geopotential")
print(profile.density_kg_m3, profile.speed_of_sound_m_s)
```

Each result includes `geometric_altitude_m`, `geopotential_altitude_m`, `temperature_k`, `pressure_pa`, `density_kg_m3`, and `speed_of_sound_m_s`. A scalar input returns Python floats. Array-like input preserves its shape in NumPy arrays. Nonfinite and out-of-range altitudes raise `ValueError`.

To embed the interactive figure, keep both returned objects alive while the window is open.

```python
import matplotlib.pyplot as plt

from aerospace_toolkit.isa_plot import plot_isa

figure, slider = plot_isa(10_000)
plt.show()
```

## Model and validation

The geopotential conversion uses the standard's effective Earth radius of 6,356,766 m. Starting from 288.15 K and 101,325 Pa, the model propagates pressure and molecular-scale temperature across the seven layers. It integrates the hydrostatic equation with an exponential in isothermal layers and a power law in layers with a nonzero lapse rate. Density follows the ideal-gas law, and the speed of sound uses a heat-capacity ratio of 1.4.

Above 80 km geometric, the returned kinetic temperature uses linear interpolation of the molecular-weight ratios in Table 8. Pressure, density, and sound speed use molecular-scale temperature with the sea-level gas constant. This is a dry reference atmosphere for engineering calculations. Actual temperature, pressure, and density vary with local conditions.

- Model constants, equations, and upper-end temperature correction. [U.S. Standard Atmosphere, 1976](https://ntrs.nasa.gov/citations/19770009539)
- Layer-boundary temperature and pressure benchmarks. [NASA/TM-2005-213659, Table A1](https://ntrs.nasa.gov/api/citations/20050207438/downloads/20050207438.pdf?attachment=true#page=39)
- Geometric-altitude benchmarks for temperature, pressure, density, and sound speed. [Public Domain Aeronautical Software, Table 1](https://www.pdas.com/bigtables.html)
