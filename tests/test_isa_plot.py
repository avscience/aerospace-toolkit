import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pytest
from matplotlib.backend_bases import MouseEvent

from aerospace_toolkit.isa import MAX_GEOMETRIC_ALTITUDE_M, MAX_GEOPOTENTIAL_ALTITUDE_M, isa
from aerospace_toolkit.isa_plot import plot_isa


@pytest.mark.parametrize("kind", ["geometric", "geopotential"])
def test_slider_updates_exact_values_and_markers(kind):
    figure, slider = plot_isa(11_000, altitude_kind=kind)
    try:
        figure.canvas.draw()
        assert slider.val == 11
        assert len(figure.axes) == 5
        assert [axis.get_yscale() for axis in figure.axes[:4]] == ["linear", "log", "log", "linear"]

        # Drive the actual callback through a plotted mouse click.
        x, y = slider.ax.transData.transform((20.0, 0.5))
        for event_name in ("button_press_event", "button_release_event"):
            event = MouseEvent(event_name, figure.canvas, x, y, button=1)
            figure.canvas.callbacks.process(event_name, event)
        assert slider.val == pytest.approx(20, abs=0.2)

        maximum_m = (
            MAX_GEOMETRIC_ALTITUDE_M if kind == "geometric" else MAX_GEOPOTENTIAL_ALTITUDE_M
        )
        for altitude_km in (slider.val, slider.valmax):
            slider.set_val(altitude_km)
            state = isa(min(altitude_km * 1000, maximum_m), altitude_kind=kind)
            expected = (
                state.temperature_k, state.pressure_pa, state.density_kg_m3, state.speed_of_sound_m_s
            )
            for axis, value in zip(figure.axes[:4], expected, strict=True):
                cursor, marker = axis.lines[1:]
                assert cursor.get_xdata() == [altitude_km, altitude_km]
                assert marker.get_xdata() == [altitude_km]
                assert marker.get_ydata() == pytest.approx([value])
    finally:
        plt.close(figure)
