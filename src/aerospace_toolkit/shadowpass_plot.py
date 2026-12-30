"""Render the piecewise linear battery history."""

import matplotlib.pyplot as plt
from matplotlib.patches import Patch


def plot(rows, solar_w, load_w):
    """Draw exact saturation points and shaded eclipses for a simulation."""
    fig, ax = plt.subplots(figsize=(10, 4.4), layout="constrained")
    fig.set_facecolor("#101c32")
    ax.set_facecolor("#172944")
    times, energy = [0.0], [rows[0].start_wh]
    dark_spans = []
    shortages = []
    for row in rows:
        for duration, rate, end, eclipse in (
            (row.sunlight_min, solar_w - load_w, row.sunset_wh, False),
            (row.eclipse_min, -load_w, row.end_wh, True),
        ):
            if not duration:
                continue
            start = times[-1]
            stop = start + duration / 60
            if eclipse:
                dark_spans.append((start, stop - start))
            # Insert the instant of saturation before the flat segment.
            if rate:
                hit = start + (end - energy[-1]) / rate
                if hit < stop - 1e-12:
                    if hit > start:
                        times.append(hit)
                        energy.append(end)
                    if rate < 0:
                        shortages.append((hit, stop - hit))
            times.append(stop)
            energy.append(end)

    shadow, alert = "#33496b", "#ff936b"
    ax.broken_barh(dark_spans, (0, 1), transform=ax.get_xaxis_transform(), color=shadow)
    ax.broken_barh(shortages, (0, 0.045), transform=ax.get_xaxis_transform(), color=alert)
    ax.plot(times, energy, color="#65ebcf", lw=2.4)
    ax.set(xlim=(0, times[-1]), ylim=(-0.04 * max(1, energy[0]), max(1, energy[0] * 1.1)))
    ax.set_title("ShadowPass   /   Battery charge", loc="left", color="white", pad=22, weight="bold")
    ax.set_xlabel("Elapsed time (h)", color="white")
    ax.set_ylabel("Stored energy (Wh)", color="white")
    ax.tick_params(colors="#bacbe4", length=0, pad=7)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", alpha=0.15)
    ax.legend(handles=[Patch(color=shadow, label="Eclipse"), Patch(color=alert, label="Unmet load")],
              loc="lower right", bbox_to_anchor=(1, 1.01), ncol=2, frameon=False, labelcolor="white")
    return fig
