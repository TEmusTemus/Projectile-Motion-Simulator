import numpy as np
import pytest

from gui import (
    calculate_angle_comparison,
    calculate_wind_drag_simulation,
    parse_angle_list,
)
from projectile import (
    calculate_peak_time,
    calculate_velocity_components,
    simulate_with_wind_drag,
)


def test_analytical_derived_metrics():
    horizontal, vertical = calculate_velocity_components(20, 45)

    assert horizontal == pytest.approx(14.1421, rel=1e-4)
    assert vertical == pytest.approx(14.1421, rel=1e-4)
    assert calculate_peak_time(20, 45, 9.81) == pytest.approx(1.4416, rel=1e-4)


def test_parse_angle_list_accepts_comma_separated_angles():
    assert parse_angle_list("15, 30, 45, 60") == [15.0, 30.0, 45.0, 60.0]


@pytest.mark.parametrize("text", ["", "15, ninety", "-5, 45", "15, 91"])
def test_parse_angle_list_rejects_invalid_values(text):
    with pytest.raises(ValueError):
        parse_angle_list(text)


def test_angle_comparison_returns_one_result_per_angle():
    results = calculate_angle_comparison("20", "30, 45, 60", "9.81")

    assert [result.theta_deg for result in results] == [30.0, 45.0, 60.0]
    assert results[1].range_value == pytest.approx(40.774, rel=1e-4)
    assert all(len(result.times) == 200 for result in results)


def test_wind_drag_solver_returns_grounded_numerical_trajectory():
    times, x_values, y_values = simulate_with_wind_drag(
        20,
        45,
        9.81,
        wind_speed=5,
        drag_coefficient=0.1,
    )

    assert len(times) > 2
    assert len(times) == len(x_values) == len(y_values)
    assert times[0] == pytest.approx(0)
    assert y_values[0] == pytest.approx(0)
    assert y_values[-1] == pytest.approx(0, abs=1e-10)
    assert np.all(np.isfinite(x_values))
    assert np.max(y_values) > 0


def test_wind_drag_gui_helper_uses_numeric_inputs():
    result = calculate_wind_drag_simulation("20", "45", "9.81", "5", "0.1")

    assert result.max_height > 0
    assert result.range_value > 0
    assert result.flight_time > 0


def test_negative_drag_is_rejected():
    with pytest.raises(ValueError, match="Drag"):
        simulate_with_wind_drag(20, 45, 9.81, drag_coefficient=-0.1)
