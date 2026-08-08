import math

import numpy as np
import pytest

from projectile import (
    calculate_flight_time,
    calculate_max_height,
    calculate_range,
    calculate_trajectory,
    validate_inputs,
)


def test_known_projectile_metrics():
    assert calculate_max_height(20, 45, 9.81) == pytest.approx(10.1937, rel=1e-4)
    assert calculate_range(20, 45, 9.81) == pytest.approx(40.774, rel=1e-4)
    assert calculate_flight_time(20, 45, 9.81) == pytest.approx(2.883, rel=1e-4)


def test_trajectory_has_requested_samples_and_zero_height_endpoints():
    times, x_values, y_values = calculate_trajectory(20, 45, 9.81, samples=200)

    assert len(times) == 200
    assert len(x_values) == 200
    assert len(y_values) == 200
    assert times[0] == pytest.approx(0)
    assert x_values[0] == pytest.approx(0)
    assert y_values[0] == pytest.approx(0)
    assert y_values[-1] == pytest.approx(0, abs=1e-10)


def test_zero_degree_launch_is_stationary_on_the_ground():
    times, x_values, y_values = calculate_trajectory(20, 0, 9.81)

    assert np.allclose(times, 0)
    assert np.allclose(x_values, 0)
    assert np.allclose(y_values, 0)


def test_ninety_degree_launch_has_no_horizontal_range():
    _, x_values, y_values = calculate_trajectory(20, 90, 9.81)

    assert np.allclose(x_values, 0, atol=1e-12)
    assert y_values.max() == pytest.approx(20**2 / (2 * 9.81), abs=1e-3)


def test_invalid_sample_count_is_rejected():
    with pytest.raises(ValueError, match="samples"):
        calculate_trajectory(20, 45, 9.81, samples=1)


@pytest.mark.parametrize(
    "values",
    [
        (0, 45, 9.81),
        (-1, 45, 9.81),
        (20, -1, 9.81),
        (20, 91, 9.81),
        (20, 45, 0),
        (math.inf, 45, 9.81),
        (20, math.nan, 9.81),
        (20, 45, math.inf),
    ],
)
@pytest.mark.parametrize(
    "function",
    [
        calculate_flight_time,
        calculate_max_height,
        calculate_range,
        calculate_trajectory,
    ],
)
def test_public_calculations_reject_invalid_inputs(function, values):
    with pytest.raises(ValueError):
        function(*values)


def test_validate_inputs_accepts_valid_boundary_values():
    validate_inputs(20, 0, 9.81)
    validate_inputs(20, 90, 9.81)
