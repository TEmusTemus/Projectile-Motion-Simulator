"""Matplotlib presentation logic for projectile trajectories."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure


def plot_trajectory(
    times: np.ndarray,
    x_values: np.ndarray,
    y_values: np.ndarray,
    *,
    peak_x: float | None = None,
    peak_y: float | None = None,
    figure: Figure | None = None,
) -> tuple[Figure, plt.Axes]:
    """Plot a trajectory and highlight its analytical or sampled peak."""
    del times  # Time is not needed for the distance-height view.

    if figure is None:
        fig, ax = plt.subplots()
    else:
        fig = figure
        ax = fig.add_subplot(111)
    ax.plot(x_values, y_values, label="Trajectory")

    if peak_x is None or peak_y is None:
        peak_index = int(np.argmax(y_values))
        marker_x = x_values[peak_index]
        marker_y = y_values[peak_index]
    else:
        marker_x = peak_x
        marker_y = peak_y

    ax.scatter(
        marker_x,
        marker_y,
        color="red",
        zorder=3,
        label="Maximum height",
    )

    ax.set_xlabel("Distance (m)")
    ax.set_ylabel("Height (m)")
    ax.set_title("Projectile Motion Trajectory")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    return fig, ax


def plot_comparison(
    trajectories: list[tuple[str, np.ndarray, np.ndarray]],
    figure: Figure | None = None,
) -> tuple[Figure, plt.Axes]:
    """Plot multiple labeled projectile trajectories on one set of axes."""
    if figure is None:
        fig, ax = plt.subplots()
    else:
        fig = figure
        ax = fig.add_subplot(111)

    for label, x_values, y_values in trajectories:
        ax.plot(x_values, y_values, label=label)

    ax.set_xlabel("Distance (m)")
    ax.set_ylabel("Height (m)")
    ax.set_title("Projectile Trajectory Comparison")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    return fig, ax


def show_plot() -> None:
    """Open the currently prepared Matplotlib figure."""
    if "agg" in plt.get_backend().lower():
        return
    plt.show()
