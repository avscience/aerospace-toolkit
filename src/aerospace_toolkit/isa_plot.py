"""Interactive profiles for the standard atmosphere calculator."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.widgets import Slider

from .isa import (
    MAX_GEOMETRIC_ALTITUDE_M,
    MAX_GEOPOTENTIAL_ALTITUDE_M,
    AltitudeKind,
    isa,
)

_PROPERTIES = (
    ("Temperature", "K", "temperature_k", "#b95027", "linear", ".2f"),
    ("Pressure", "Pa", "pressure_pa", "#186a9c", "log", ".5g"),
    ("Density", "kg/m³", "density_kg_m3", "#247c68", "log", ".5g"),
    ("Speed of sound", "m/s", "speed_of_sound_m_s", "#65549e", "linear", ".2f"),
)


def plot_isa(
    initial_altitude_m: float = 0.0, *, altitude_kind: AltitudeKind = "geometric"
) -> tuple[Figure, Slider]:
    """Build four profiles and an altitude slider. Retain the slider while open."""
    initial = isa(float(initial_altitude_m), altitude_kind=altitude_kind)
    maximum_m = (
        MAX_GEOMETRIC_ALTITUDE_M if altitude_kind == "geometric"
        else MAX_GEOPOTENTIAL_ALTITUDE_M
    )
    altitudes_m = np.linspace(0, maximum_m, 861)
    profiles = isa(altitudes_m, altitude_kind=altitude_kind)
    altitude_km = float(initial_altitude_m) / 1000

    figure, axes = plt.subplots(2, 2, sharex=True, figsize=(10, 7))
    figure.suptitle("International Standard Atmosphere", fontsize=17, fontweight="bold")
    figure.subplots_adjust(left=0.11, right=0.96, top=0.88, bottom=0.20, hspace=0.34, wspace=0.30)

    panels = []
    for axis, (label, unit, attr, color, scale, fmt) in zip(axes.flat, _PROPERTIES, strict=True):
        y = getattr(profiles, attr)
        axis.plot(altitudes_m / 1000, y, color=color, linewidth=2)
        axis.set(xlim=(0, maximum_m / 1000), yscale=scale, ylabel=unit)
        axis.grid(alpha=0.22)
        value = getattr(initial, attr)
        cursor = axis.axvline(altitude_km, color="#606c7c", linestyle="--", linewidth=1)
        marker, = axis.plot([altitude_km], [value], "o", color=color, markeredgecolor="white")
        title = axis.set_title(f"{label} · {value:{fmt}} {unit}", loc="left", fontsize=11)
        panels.append((cursor, marker, title, label, unit, attr, fmt))

    for axis in axes[-1]:
        axis.set_xlabel(f"{altitude_kind.capitalize()} altitude (km)")

    slider = Slider(
        figure.add_axes((0.23, 0.075, 0.55, 0.035)),
        label="Altitude (km)",
        valmin=0,
        valmax=maximum_m / 1000,
        valinit=altitude_km,
        valfmt="%.3f",
        color="#186a9c",
    )

    def update(selected_km):
        # A km-to-m round trip can round the slider's upper endpoint upward.
        state = isa(min(selected_km * 1000, maximum_m), altitude_kind=altitude_kind)
        for cursor, marker, title, label, unit, attr, fmt in panels:
            value = getattr(state, attr)
            cursor.set_xdata([selected_km, selected_km])
            marker.set_data([selected_km], [value])
            title.set_text(f"{label} · {value:{fmt}} {unit}")
        figure.canvas.draw_idle()

    slider.on_changed(update)
    return figure, slider
