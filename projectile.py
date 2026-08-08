"""Pure projectile-motion calculations for a same-height launch and landing."""

from __future__ import annotations

import math

import numpy as np


def _radians(theta_deg: float) -> float:
    return math.radians(theta_deg)


def validate_inputs(v0: float, theta_deg: float, g: float) -> None:
    """Validate physical inputs for every public calculation function."""
    try:
        finite_values = all(math.isfinite(value) for value in (v0, theta_deg, g))
    except (TypeError, ValueError) as error:
        raise ValueError("Inputs must be finite numbers.") from error

    if not finite_values:
        raise ValueError("Inputs must be finite numbers.")
    if v0 <= 0:
        raise ValueError("Initial speed must be greater than 0.")
    if not 0 <= theta_deg <= 90:
        raise ValueError("Launch angle must be between 0 and 90 degrees.")
    if g <= 0:
        raise ValueError("Gravitational acceleration must be greater than 0.")


def calculate_velocity_components(v0: float, theta_deg: float) -> tuple[float, float]:
    """Return horizontal and vertical components of the initial velocity."""
    if not math.isfinite(v0) or v0 <= 0:
        raise ValueError("Initial speed must be finite and greater than 0.")
    if not math.isfinite(theta_deg) or not 0 <= theta_deg <= 90:
        raise ValueError("Launch angle must be finite and between 0 and 90 degrees.")

    theta_rad = _radians(theta_deg)
    return v0 * math.cos(theta_rad), v0 * math.sin(theta_rad)


def calculate_peak_time(v0: float, theta_deg: float, g: float) -> float:
    """Return the time at which the analytical trajectory reaches its peak."""
    validate_inputs(v0, theta_deg, g)
    theta_rad = _radians(theta_deg)
    return v0 * math.sin(theta_rad) / g


def calculate_flight_time(v0: float, theta_deg: float, g: float) -> float:
    """Return total time in the air for a same-height launch and landing."""
    validate_inputs(v0, theta_deg, g)
    theta_rad = _radians(theta_deg)
    return 2 * v0 * math.sin(theta_rad) / g


def calculate_max_height(v0: float, theta_deg: float, g: float) -> float:
    """Return the maximum height above the launch point."""
    validate_inputs(v0, theta_deg, g)
    theta_rad = _radians(theta_deg)
    return (v0**2 * math.sin(theta_rad) ** 2) / (2 * g)


def calculate_range(v0: float, theta_deg: float, g: float) -> float:
    """Return the horizontal distance traveled before landing."""
    validate_inputs(v0, theta_deg, g)
    theta_rad = _radians(theta_deg)
    return (v0**2 * math.sin(2 * theta_rad)) / g


def calculate_trajectory(
    v0: float,
    theta_deg: float,
    g: float,
    samples: int = 200,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return time, horizontal position, and height samples."""
    validate_inputs(v0, theta_deg, g)
    if not isinstance(samples, int) or isinstance(samples, bool) or samples < 2:
        raise ValueError("samples must be an integer of at least 2")

    theta_rad = _radians(theta_deg)
    flight_time = calculate_flight_time(v0, theta_deg, g)
    times = np.linspace(0, flight_time, samples)

    horizontal_velocity = v0 * math.cos(theta_rad)
    vertical_velocity = v0 * math.sin(theta_rad)
    x_values = horizontal_velocity * times
    y_values = vertical_velocity * times - 0.5 * g * times**2

    # Prevent tiny negative values at the landing point caused by rounding.
    y_values = np.maximum(y_values, 0.0)
    return times, x_values, y_values


def simulate_with_wind_drag(
    v0: float,
    theta_deg: float,
    g: float,
    wind_speed: float = 0.0,
    drag_coefficient: float = 0.0,
    dt: float = 0.01,
    max_time: float = 60.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Simulate a projectile with constant wind and linear air resistance."""
    validate_inputs(v0, theta_deg, g)
    try:
        finite_parameters = all(
            math.isfinite(value)
            for value in (wind_speed, drag_coefficient, dt, max_time)
        )
    except (TypeError, ValueError) as error:
        raise ValueError("Wind and numerical parameters must be finite numbers.") from error

    if not finite_parameters:
        raise ValueError("Wind and numerical parameters must be finite numbers.")
    if drag_coefficient < 0:
        raise ValueError("Drag coefficient must be non-negative.")
    if dt <= 0:
        raise ValueError("Time step must be greater than 0.")
    if max_time <= 0:
        raise ValueError("Maximum simulation time must be greater than 0.")

    theta_rad = _radians(theta_deg)
    vx = v0 * math.cos(theta_rad)
    vy = v0 * math.sin(theta_rad)
    x = 0.0
    y = 0.0
    time = 0.0
    times = [time]
    x_values = [x]
    y_values = [y]

    steps = math.ceil(max_time / dt)
    for _ in range(steps):
        previous_time = time
        previous_x = x
        previous_y = y

        horizontal_acceleration = -drag_coefficient * (vx - wind_speed)
        vertical_acceleration = -g - drag_coefficient * vy
        vx += horizontal_acceleration * dt
        vy += vertical_acceleration * dt
        x += vx * dt
        y += vy * dt
        time = min(time + dt, max_time)

        if y < 0:
            crossing_fraction = previous_y / (previous_y - y) if previous_y != y else 0.0
            times.append(previous_time + crossing_fraction * (time - previous_time))
            x_values.append(previous_x + crossing_fraction * (x - previous_x))
            y_values.append(0.0)
            return np.asarray(times), np.asarray(x_values), np.asarray(y_values)

        times.append(time)
        x_values.append(x)
        y_values.append(y)

        if time >= max_time:
            break

    raise ValueError("The projectile did not reach the ground within the maximum simulation time.")
