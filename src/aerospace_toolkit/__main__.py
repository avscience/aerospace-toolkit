"""Command-line interface for the standard atmosphere calculator."""

import argparse

from .isa import isa


def main() -> None:
    parser = argparse.ArgumentParser(description="Calculate properties of the standard atmosphere.")
    parser.add_argument("altitude_m", type=float, nargs="?", default=0.0, help="altitude in meters")
    parser.add_argument("--geopotential", action="store_true", help="interpret altitude as geopotential")
    parser.add_argument("--plot", action="store_true", help="open interactive altitude profiles")
    args = parser.parse_args()
    altitude_kind = "geopotential" if args.geopotential else "geometric"
    try:
        state = isa(args.altitude_m, altitude_kind=altitude_kind)
    except ValueError as error:
        parser.error(str(error))

    print(f"Geometric altitude     {state.geometric_altitude_m:14.3f} m")
    print(f"Geopotential altitude  {state.geopotential_altitude_m:14.3f} m")
    print(f"Temperature            {state.temperature_k:14.3f} K")
    print(f"Pressure               {state.pressure_pa:14.6g} Pa")
    print(f"Density                {state.density_kg_m3:14.6g} kg/m^3")
    print(f"Speed of sound         {state.speed_of_sound_m_s:14.3f} m/s")

    if args.plot:
        import matplotlib.pyplot as plt

        from .isa_plot import plot_isa

        # Keep the slider alive for the duration of the GUI event loop.
        _figure, _slider = plot_isa(args.altitude_m, altitude_kind=altitude_kind)
        plt.show(block=True)


if __name__ == "__main__":
    main()
