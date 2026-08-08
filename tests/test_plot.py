import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pytest

import plot as plot_module
from plot import plot_comparison, plot_trajectory


def test_plot_trajectory_returns_labeled_figure_with_peak_marker():
    times = np.linspace(0, 2.883, 200)
    x_values = np.linspace(0, 40.774, 200)
    y_values = 10.19 * 4 * (times / times[-1]) * (1 - times / times[-1])

    fig, ax = plot_trajectory(times, x_values, y_values)

    assert ax.get_xlabel() == "Distance (m)"
    assert ax.get_ylabel() == "Height (m)"
    assert len(ax.lines) == 1
    assert len(ax.collections) >= 1
    assert any(
        "Maximum height" in text.get_text()
        for text in ax.get_legend().get_texts()
    )
    plt.close(fig)


def test_plot_trajectory_uses_supplied_analytical_peak_coordinates():
    times = np.linspace(0, 2, 5)
    x_values = np.array([0.0, 5.0, 10.0, 15.0, 20.0])
    y_values = np.array([0.0, 6.0, 9.0, 6.0, 0.0])

    fig, ax = plot_trajectory(
        times,
        x_values,
        y_values,
        peak_x=12.5,
        peak_y=9.75,
    )

    marker_coordinates = ax.collections[0].get_offsets()[0]
    assert marker_coordinates[0] == pytest.approx(12.5)
    assert marker_coordinates[1] == pytest.approx(9.75)
    plt.close(fig)


def test_plot_comparison_draws_one_line_per_angle():
    trajectories = [
        ("30°", np.array([0.0, 1.0]), np.array([0.0, 1.0])),
        ("45°", np.array([0.0, 1.0]), np.array([0.0, 2.0])),
    ]

    fig, ax = plot_comparison(trajectories)

    assert len(ax.lines) == 2
    assert ax.get_xlabel() == "Distance (m)"
    assert ax.get_ylabel() == "Height (m)"
    assert {text.get_text() for text in ax.get_legend().get_texts()} == {"30°", "45°"}
    plt.close(fig)


def test_plot_trajectory_does_not_show_during_rendering(monkeypatch):
    shown = False

    def record_show():
        nonlocal shown
        shown = True

    monkeypatch.setattr(plot_module.plt, "show", record_show)
    times = np.linspace(0, 1, 3)
    x_values = np.array([0.0, 1.0, 2.0])
    y_values = np.array([0.0, 1.0, 0.0])

    fig, _ = plot_trajectory(times, x_values, y_values)

    assert shown is False
    plt.close(fig)


def test_show_plot_skips_noninteractive_backend(monkeypatch):
    shown = False

    def record_show():
        nonlocal shown
        shown = True

    monkeypatch.setattr(plot_module.plt, "show", record_show)

    plot_module.show_plot()

    assert shown is False
