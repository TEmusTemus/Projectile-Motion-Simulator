"""Command-line interface for the projectile motion simulator."""

from __future__ import annotations

import projectile
from projectile import (
    calculate_flight_time,
    calculate_max_height,
    calculate_range,
    calculate_trajectory,
)


def parse_float(raw: str, default: float) -> float:
    """Parse one numeric input, using default when the input is blank."""
    value = raw.strip()
    if not value:
        return default

    try:
        return float(value)
    except ValueError as error:
        raise ValueError("Input must be a number.") from error


def validate_inputs(v0: float, theta_deg: float, g: float) -> None:
    """Delegate CLI validation to the physics module."""
    projectile.validate_inputs(v0, theta_deg, g)


def _print_intro() -> None:
    print("Projectile Motion Simulator")
    print("Simulate the trajectory of a projectile launched at a chosen speed and angle.")


def _prompt_float(label: str, default: float) -> float:
    while True:
        try:
            return parse_float(input(f"{label} [{default}]: "), default)
        except ValueError as error:
            print(f"Invalid input: {error}")


def _prompt_inputs() -> tuple[float, float, float]:
    while True:
        v0 = _prompt_float("Speed (m/s)", 20)
        theta_deg = _prompt_float("Angle (degrees)", 45)
        g = _prompt_float("Gravity (m/s^2)", 9.81)

        try:
            validate_inputs(v0, theta_deg, g)
            return v0, theta_deg, g
        except ValueError as error:
            print(f"Invalid input: {error}")
            print("Please enter the values again.")


def main() -> None:
    """Prompt for inputs, print metrics, and display the trajectory plot."""
    _print_intro()
    from plot import plot_trajectory, show_plot

    v0, theta_deg, g = _prompt_inputs()
    flight_time = calculate_flight_time(v0, theta_deg, g)
    max_height = calculate_max_height(v0, theta_deg, g)
    range_value = calculate_range(v0, theta_deg, g)
    times, x_values, y_values = calculate_trajectory(v0, theta_deg, g)

    print(f"\nMax Height: {max_height:.2f} m")
    print(f"Range:      {range_value:.2f} m")
    print(f"Time:       {flight_time:.2f} s")

    plot_trajectory(
        times,
        x_values,
        y_values,
        peak_x=range_value / 2,
        peak_y=max_height,
    )
    show_plot()


if __name__ == "__main__":
    main()
