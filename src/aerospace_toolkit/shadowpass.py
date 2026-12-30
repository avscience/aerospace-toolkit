"""Ideal circular-orbit eclipse and battery model. See docs/shadowpass.md."""

import argparse
import csv
from dataclasses import dataclass, fields
from math import acos, asin, cos, isfinite, pi, radians, sqrt, ulp
from pathlib import Path

EARTH_KM = 6371.0084
MU = 398600.435507  # km^3/s^2


@dataclass(frozen=True)
class Cycle:
    orbit: int
    sunlight_min: float
    eclipse_min: float
    start_wh: float
    sunset_wh: float
    end_wh: float
    spilled_wh: float
    unmet_wh: float


def durations(altitude_km: float, beta_deg: float) -> tuple[float, float]:
    """Return sunlight and eclipse minutes under a cylindrical shadow."""
    if not 0 < altitude_km <= 100_000 or not -90 <= beta_deg <= 90:
        raise ValueError("Altitude must be in (0, 100000] km and beta in [-90, 90] degrees")
    radius = EARTH_KM + altitude_km
    period = 2 * pi * sqrt(radius**3 / MU) / 60
    ratio = EARTH_KM / radius
    beta = radians(abs(beta_deg))
    # Degree conversion and asin can round in opposite directions at tangency.
    critical = asin(ratio)
    if beta >= critical - 4 * ulp(critical):
        return period, 0.0
    half_arc = acos(min(1.0, sqrt(1 - ratio**2) / cos(beta)))
    dark = period * half_arc / pi
    return period - dark, dark


def simulate(*, altitude_km=500, beta_deg=0, solar_w=20, load_w=14,
             battery_wh=20, orbits=8) -> list[Cycle]:
    """Start full at sunrise, tracking energy losses at both storage limits."""
    if not all(isfinite(v) and v >= 0 for v in (solar_w, load_w, battery_wh)):
        raise ValueError("Power and capacity must be finite and nonnegative")
    if type(orbits) is not int or not 1 <= orbits <= 10_000:
        raise ValueError("Orbits must be an integer from 1 to 10000")
    light, dark = durations(altitude_km, beta_deg)
    gain = (solar_w - load_w) * light / 60
    drain = load_w * dark / 60
    charge = battery_wh
    results = []
    for i in range(1, orbits + 1):
        available = charge + gain
        sunset = min(battery_wh, max(0.0, available))
        spill = max(0.0, available - battery_wh)
        unmet = max(0.0, -available) + max(0.0, drain - sunset)
        end = max(0.0, sunset - drain)
        results.append(Cycle(i, light, dark, charge, sunset, end, spill, unmet))
        charge = end
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--altitude", type=float, default=500, help="Circular altitude (km)")
    parser.add_argument("--beta", type=float, default=0, help="Sun elevation relative to orbit plane (deg)")
    parser.add_argument("--solar", type=float, default=20, help="Solar power input during sunlight (W)")
    parser.add_argument("--load", type=float, default=14, help="Continuous demand (W)")
    parser.add_argument("--battery", type=float, default=20, help="Usable battery capacity (Wh)")
    parser.add_argument("--orbits", type=int, default=8, help="Number of cycles")
    parser.add_argument("--csv", type=Path, help="Write per-orbit data to a new file")
    parser.add_argument("--plot", action="store_true", help="Show battery history")
    args = parser.parse_args(argv)
    try:
        rows = simulate(altitude_km=args.altitude, beta_deg=args.beta, solar_w=args.solar,
                        load_w=args.load, battery_wh=args.battery, orbits=args.orbits)
        if args.csv:
            with args.csv.open("x", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, [f.name for f in fields(Cycle)])
                writer.writeheader()
                writer.writerows(vars(row) for row in rows)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    first = rows[0]
    period = first.sunlight_min + first.eclipse_min
    margin = (args.solar * first.sunlight_min - args.load * period) / 60
    print(f"Period {period:.2f} min | Eclipse {first.eclipse_min:.2f} min")
    print(f"Generation minus demand {margin:+.2f} Wh/orbit")
    print(f"Final charge {rows[-1].end_wh:.2f} Wh | Unmet demand {sum(r.unmet_wh for r in rows):.2f} Wh")
    failure = next((r.orbit for r in rows if r.unmet_wh > 1e-10), None)
    print(f"First shortfall on orbit {failure}" if failure else "Load served throughout simulation")
    if args.plot:
        from aerospace_toolkit.shadowpass_plot import plot
        import matplotlib.pyplot as plt

        plot(rows, args.solar, args.load)
        plt.show()


if __name__ == "__main__":
    main()
