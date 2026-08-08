"""English Tkinter interface for the projectile motion simulator."""

from __future__ import annotations

from dataclasses import dataclass

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import projectile
from main import parse_float
from plot import plot_comparison, plot_trajectory
from presets import get_preset, preset_names


DEFAULT_SPEED = 20.0
DEFAULT_ANGLE = 45.0
DEFAULT_GRAVITY = 9.81
DEFAULT_COMPARE_ANGLES = "15, 30, 45, 60, 75"
DEFAULT_WIND_SPEED = 0.0
DEFAULT_DRAG_COEFFICIENT = 0.1

HELP_TEXT = """Projectile Motion Simulator
===========================

How to Use
----------
Choose a tab, enter values, and press the action button for that mode.
Earth is selected by default. Choosing Moon or Mars updates the gravity field.
Wind speed and drag coefficient remain user-controlled.

Basic Simulation
----------------
Uses the analytical same-height projectile equations. It reports maximum
height, range, flight time, time to peak, and velocity components.

Compare Angles
--------------
Enter angles separated by commas, for example: 15, 30, 45, 60, 75.
The mode draws every trajectory together and shows a comparison table.

Animation
---------
Press Start Animation to see the projectile point move along its trajectory.
Stop pauses the animation and Reset clears the plot.

Wind & Air Resistance
---------------------
This mode uses a numerical Euler model. Wind speed is measured in m/s and the
linear drag coefficient is measured in 1/s. Positive wind pushes right.

Key Equations
-------------
vx = v0 * cos(theta)
vy = v0 * sin(theta)
Maximum height = v0^2 * sin(theta)^2 / (2 * g)
Range = v0^2 * sin(2 * theta) / g
Flight time = 2 * v0 * sin(theta) / g

Units and Assumptions
---------------------
Angles are entered in degrees. Distance is measured in meters and time in
seconds. Basic, comparison, and animation modes assume launch and landing at
the same height. The wind/drag model is simplified for educational use.

About
-----
Built with Python, Tkinter, NumPy, and Matplotlib.
"""


@dataclass(frozen=True)
class SimulationResult:
    """Metrics and trajectory data for one simulation."""

    max_height: float
    range_value: float
    flight_time: float
    peak_time: float
    horizontal_velocity: float
    vertical_velocity: float
    times: np.ndarray
    x_values: np.ndarray
    y_values: np.ndarray


@dataclass(frozen=True)
class ComparisonResult:
    """Analytical result for one launch angle."""

    theta_deg: float
    max_height: float
    range_value: float
    flight_time: float
    peak_time: float
    horizontal_velocity: float
    vertical_velocity: float
    times: np.ndarray
    x_values: np.ndarray
    y_values: np.ndarray


def _parse_basic_values(
    speed_text: str,
    angle_text: str,
    gravity_text: str,
) -> tuple[float, float, float]:
    v0 = parse_float(speed_text, DEFAULT_SPEED)
    theta_deg = parse_float(angle_text, DEFAULT_ANGLE)
    g = parse_float(gravity_text, DEFAULT_GRAVITY)
    projectile.validate_inputs(v0, theta_deg, g)
    return v0, theta_deg, g


def _create_simulation_result(
    v0: float,
    theta_deg: float,
    g: float,
    times: np.ndarray,
    x_values: np.ndarray,
    y_values: np.ndarray,
) -> SimulationResult:
    horizontal_velocity, vertical_velocity = projectile.calculate_velocity_components(
        v0,
        theta_deg,
    )
    peak_index = int(np.argmax(y_values))
    return SimulationResult(
        max_height=float(np.max(y_values)),
        range_value=float(x_values[-1]),
        flight_time=float(times[-1]),
        peak_time=float(times[peak_index]),
        horizontal_velocity=horizontal_velocity,
        vertical_velocity=vertical_velocity,
        times=times,
        x_values=x_values,
        y_values=y_values,
    )


def calculate_simulation(
    speed_text: str,
    angle_text: str,
    gravity_text: str,
) -> SimulationResult:
    """Parse basic fields and calculate the analytical trajectory."""
    v0, theta_deg, g = _parse_basic_values(speed_text, angle_text, gravity_text)
    times, x_values, y_values = projectile.calculate_trajectory(v0, theta_deg, g)
    return _create_simulation_result(v0, theta_deg, g, times, x_values, y_values)


def parse_angle_list(text: str) -> list[float]:
    """Parse and validate comma-separated launch angles."""
    if not text.strip():
        raise ValueError("Enter at least one launch angle.")

    angles: list[float] = []
    for raw_angle in text.split(","):
        if not raw_angle.strip():
            raise ValueError("Angles must be comma-separated numbers.")
        try:
            angle = float(raw_angle.strip())
        except ValueError as error:
            raise ValueError("Each angle must be a number.") from error
        projectile.validate_inputs(1.0, angle, 1.0)
        angles.append(angle)
    return angles


def calculate_angle_comparison(
    speed_text: str,
    angles_text: str,
    gravity_text: str,
) -> tuple[ComparisonResult, ...]:
    """Calculate analytical trajectories for multiple launch angles."""
    v0 = parse_float(speed_text, DEFAULT_SPEED)
    g = parse_float(gravity_text, DEFAULT_GRAVITY)
    angles = parse_angle_list(angles_text)

    results: list[ComparisonResult] = []
    for theta_deg in angles:
        projectile.validate_inputs(v0, theta_deg, g)
        times, x_values, y_values = projectile.calculate_trajectory(v0, theta_deg, g)
        horizontal_velocity, vertical_velocity = projectile.calculate_velocity_components(
            v0,
            theta_deg,
        )
        peak_time = projectile.calculate_peak_time(v0, theta_deg, g)
        results.append(
            ComparisonResult(
                theta_deg=theta_deg,
                max_height=projectile.calculate_max_height(v0, theta_deg, g),
                range_value=projectile.calculate_range(v0, theta_deg, g),
                flight_time=projectile.calculate_flight_time(v0, theta_deg, g),
                peak_time=peak_time,
                horizontal_velocity=horizontal_velocity,
                vertical_velocity=vertical_velocity,
                times=times,
                x_values=x_values,
                y_values=y_values,
            )
        )
    return tuple(results)


def calculate_wind_drag_simulation(
    speed_text: str,
    angle_text: str,
    gravity_text: str,
    wind_text: str,
    drag_text: str,
) -> SimulationResult:
    """Parse wind/drag fields and calculate a numerical trajectory."""
    v0, theta_deg, g = _parse_basic_values(speed_text, angle_text, gravity_text)
    wind_speed = parse_float(wind_text, DEFAULT_WIND_SPEED)
    drag_coefficient = parse_float(drag_text, DEFAULT_DRAG_COEFFICIENT)
    times, x_values, y_values = projectile.simulate_with_wind_drag(
        v0,
        theta_deg,
        g,
        wind_speed=wind_speed,
        drag_coefficient=drag_coefficient,
    )
    return _create_simulation_result(v0, theta_deg, g, times, x_values, y_values)


class ProjectileMotionApp:
    """Four-tab desktop application for projectile simulations."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Projectile Motion Simulator")
        self.root.geometry("1200x760")
        self.root.minsize(950, 620)

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.animation: FuncAnimation | None = None
        self.basic_figure: Figure | None = None
        self.basic_canvas: FigureCanvasTkAgg | None = None
        self.compare_figure: Figure | None = None
        self.compare_canvas: FigureCanvasTkAgg | None = None
        self.animation_figure: Figure | None = None
        self.animation_canvas: FigureCanvasTkAgg | None = None
        self.wind_figure: Figure | None = None
        self.wind_canvas: FigureCanvasTkAgg | None = None

        self._build_basic_tab()
        self._build_compare_tab()
        self._build_animation_tab()
        self._build_wind_drag_tab()
        self._build_help_tab()

        # Compatibility aliases for the original Basic Simulation API.
        self.speed_var = self.basic_speed_var
        self.angle_var = self.basic_angle_var
        self.gravity_var = self.basic_gravity_var
        self.max_height_var = self.basic_max_height_var
        self.range_var = self.basic_range_var
        self.time_var = self.basic_time_var
        self.figure = None
        self.canvas = None
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _create_mode_layout(self, title: str) -> tuple[ttk.Frame, ttk.Frame]:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text=title)
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(0, weight=1)

        controls = ttk.Frame(tab, padding=18)
        controls.grid(row=0, column=0, sticky="ns")
        plot_frame = ttk.Frame(tab, padding=(0, 18, 18, 18))
        plot_frame.grid(row=0, column=1, sticky="nsew")
        plot_frame.rowconfigure(0, weight=1)
        plot_frame.columnconfigure(0, weight=1)

        ttk.Label(
            controls,
            text=title,
            font=("TkDefaultFont", 14, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        return controls, plot_frame

    @staticmethod
    def _add_input(
        parent: ttk.Frame,
        row: int,
        label: str,
        variable: tk.StringVar,
    ) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=4)
        ttk.Entry(parent, textvariable=variable, width=18).grid(
            row=row,
            column=1,
            sticky="ew",
            padx=(14, 0),
            pady=4,
        )

    def _add_preset(
        self,
        parent: ttk.Frame,
        row: int,
        variable: tk.StringVar,
        gravity_variable: tk.StringVar,
        attribute_name: str,
    ) -> None:
        ttk.Label(parent, text="Preset").grid(row=row, column=0, sticky="w", pady=4)
        combo = ttk.Combobox(
            parent,
            textvariable=variable,
            values=preset_names(),
            state="readonly",
            width=16,
        )
        combo.grid(row=row, column=1, sticky="ew", padx=(14, 0), pady=4)
        combo.bind(
            "<<ComboboxSelected>>",
            lambda _event: self._apply_preset(variable, gravity_variable),
        )
        setattr(self, attribute_name, combo)

    @staticmethod
    def _apply_preset(
        preset_variable: tk.StringVar,
        gravity_variable: tk.StringVar,
    ) -> None:
        gravity_variable.set(f"{get_preset(preset_variable.get()).gravity:g}")

    @staticmethod
    def _add_metric(
        parent: ttk.LabelFrame,
        row: int,
        label: str,
        variable: tk.StringVar,
    ) -> None:
        ttk.Label(parent, text=f"{label}:").grid(row=row, column=0, sticky="w", pady=3)
        ttk.Label(parent, textvariable=variable).grid(
            row=row,
            column=1,
            sticky="e",
            padx=(18, 0),
            pady=3,
        )

    @staticmethod
    def _add_buttons(
        parent: ttk.Frame,
        row: int,
        buttons: list[tuple[str, object]],
    ) -> None:
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(16, 12))
        for text, command in buttons:
            ttk.Button(button_frame, text=text, command=command).pack(fill="x", pady=3)

    def _build_basic_tab(self) -> None:
        controls, self.basic_plot_frame = self._create_mode_layout("Basic Simulation")
        self.basic_preset_var = tk.StringVar(value="Earth")
        self.basic_speed_var = tk.StringVar(value="20")
        self.basic_angle_var = tk.StringVar(value="45")
        self.basic_gravity_var = tk.StringVar(value="9.81")
        self.basic_max_height_var = tk.StringVar(value="-")
        self.basic_range_var = tk.StringVar(value="-")
        self.basic_time_var = tk.StringVar(value="-")
        self.basic_peak_time_var = tk.StringVar(value="-")
        self.basic_horizontal_velocity_var = tk.StringVar(value="-")
        self.basic_vertical_velocity_var = tk.StringVar(value="-")

        ttk.Label(
            controls,
            text="Analytical same-height projectile model.",
            wraplength=270,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))
        self._add_preset(
            controls,
            2,
            self.basic_preset_var,
            self.basic_gravity_var,
            "basic_preset_combo",
        )
        self._add_input(controls, 3, "Speed (m/s)", self.basic_speed_var)
        self._add_input(controls, 4, "Angle (degrees)", self.basic_angle_var)
        self._add_input(controls, 5, "Gravity (m/s²)", self.basic_gravity_var)
        self._add_buttons(
            controls,
            6,
            [
                ("Run Simulation", self.run_basic_simulation),
                ("Save Plot", self.save_basic_plot),
                ("Reset", self.reset_basic),
            ],
        )

        results = ttk.LabelFrame(controls, text="Results", padding=10)
        results.grid(row=7, column=0, columnspan=2, sticky="ew")
        metrics = [
            ("Max Height", self.basic_max_height_var),
            ("Range", self.basic_range_var),
            ("Flight Time", self.basic_time_var),
            ("Time to Peak", self.basic_peak_time_var),
            ("Horizontal Velocity", self.basic_horizontal_velocity_var),
            ("Vertical Velocity", self.basic_vertical_velocity_var),
        ]
        for row, (label, variable) in enumerate(metrics):
            self._add_metric(results, row, label, variable)

    def _build_compare_tab(self) -> None:
        controls, self.compare_plot_frame = self._create_mode_layout("Compare Angles")
        self.compare_preset_var = tk.StringVar(value="Earth")
        self.compare_speed_var = tk.StringVar(value="20")
        self.compare_gravity_var = tk.StringVar(value="9.81")
        self.compare_angles_var = tk.StringVar(value=DEFAULT_COMPARE_ANGLES)
        self.compare_tree: ttk.Treeview

        ttk.Label(
            controls,
            text="Compare analytical trajectories for several launch angles.",
            wraplength=270,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))
        self._add_preset(
            controls,
            2,
            self.compare_preset_var,
            self.compare_gravity_var,
            "compare_preset_combo",
        )
        self._add_input(controls, 3, "Speed (m/s)", self.compare_speed_var)
        self._add_input(controls, 4, "Gravity (m/s²)", self.compare_gravity_var)
        self._add_input(controls, 5, "Angles (comma-separated)", self.compare_angles_var)
        self._add_buttons(
            controls,
            6,
            [
                ("Compare Angles", self.run_angle_comparison),
                ("Save Plot", self.save_compare_plot),
                ("Reset", self.reset_compare),
            ],
        )

        table_frame = ttk.LabelFrame(controls, text="Comparison", padding=6)
        table_frame.grid(row=7, column=0, columnspan=2, sticky="ew")
        columns = ("angle", "height", "range", "time")
        self.compare_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=8,
        )
        headings = {
            "angle": "Angle",
            "height": "Max Height",
            "range": "Range",
            "time": "Time",
        }
        for column in columns:
            self.compare_tree.heading(column, text=headings[column])
            self.compare_tree.column(column, width=78, anchor="center")
        self.compare_tree.grid(row=0, column=0, sticky="ew")

    def _build_animation_tab(self) -> None:
        controls, self.animation_plot_frame = self._create_mode_layout("Animation")
        self.animation_preset_var = tk.StringVar(value="Earth")
        self.animation_speed_var = tk.StringVar(value="20")
        self.animation_angle_var = tk.StringVar(value="45")
        self.animation_gravity_var = tk.StringVar(value="9.81")

        ttk.Label(
            controls,
            text="Animate one analytical projectile along its trajectory.",
            wraplength=270,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))
        self._add_preset(
            controls,
            2,
            self.animation_preset_var,
            self.animation_gravity_var,
            "animation_preset_combo",
        )
        self._add_input(controls, 3, "Speed (m/s)", self.animation_speed_var)
        self._add_input(controls, 4, "Angle (degrees)", self.animation_angle_var)
        self._add_input(controls, 5, "Gravity (m/s²)", self.animation_gravity_var)
        self._add_buttons(
            controls,
            6,
            [
                ("Start Animation", self.start_animation),
                ("Stop", self.stop_animation),
                ("Reset", self.reset_animation),
            ],
        )

    def _build_wind_drag_tab(self) -> None:
        controls, self.wind_plot_frame = self._create_mode_layout("Wind & Air Resistance")
        self.wind_preset_var = tk.StringVar(value="Earth")
        self.wind_speed_var = tk.StringVar(value="20")
        self.wind_angle_var = tk.StringVar(value="45")
        self.wind_gravity_var = tk.StringVar(value="9.81")
        self.wind_value_var = tk.StringVar(value="0")
        self.drag_value_var = tk.StringVar(value=str(DEFAULT_DRAG_COEFFICIENT))
        self.wind_max_height_var = tk.StringVar(value="-")
        self.wind_range_var = tk.StringVar(value="-")
        self.wind_time_var = tk.StringVar(value="-")

        ttk.Label(
            controls,
            text="Numerical Euler model with constant wind and linear drag.",
            wraplength=270,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))
        self._add_preset(
            controls,
            2,
            self.wind_preset_var,
            self.wind_gravity_var,
            "wind_preset_combo",
        )
        self._add_input(controls, 3, "Speed (m/s)", self.wind_speed_var)
        self._add_input(controls, 4, "Angle (degrees)", self.wind_angle_var)
        self._add_input(controls, 5, "Gravity (m/s²)", self.wind_gravity_var)
        self._add_input(controls, 6, "Wind Speed (m/s)", self.wind_value_var)
        self._add_input(controls, 7, "Drag Coefficient (1/s)", self.drag_value_var)
        self._add_buttons(
            controls,
            8,
            [
                ("Run Simulation", self.run_wind_drag_simulation),
                ("Save Plot", self.save_wind_plot),
                ("Reset", self.reset_wind_drag),
            ],
        )

        results = ttk.LabelFrame(controls, text="Results", padding=10)
        results.grid(row=9, column=0, columnspan=2, sticky="ew")
        for row, (label, variable) in enumerate(
            [
                ("Max Height", self.wind_max_height_var),
                ("Range", self.wind_range_var),
                ("Flight Time", self.wind_time_var),
            ]
        ):
            self._add_metric(results, row, label, variable)

    def _build_help_tab(self) -> None:
        tab = ttk.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text="Help / About")
        tab.rowconfigure(0, weight=1)
        tab.columnconfigure(0, weight=1)

        self.help_text = tk.Text(tab, wrap="word", padx=16, pady=16)
        self.help_text.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=self.help_text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.help_text.configure(yscrollcommand=scrollbar.set)
        self.help_text.insert("1.0", HELP_TEXT)
        self.help_text.configure(state="disabled")

    @staticmethod
    def _set_basic_results(result: SimulationResult, app: "ProjectileMotionApp") -> None:
        app.basic_max_height_var.set(f"{result.max_height:.2f} m")
        app.basic_range_var.set(f"{result.range_value:.2f} m")
        app.basic_time_var.set(f"{result.flight_time:.2f} s")
        app.basic_peak_time_var.set(f"{result.peak_time:.2f} s")
        app.basic_horizontal_velocity_var.set(f"{result.horizontal_velocity:.2f} m/s")
        app.basic_vertical_velocity_var.set(f"{result.vertical_velocity:.2f} m/s")

    def _clear_figure(
        self,
        frame: ttk.Frame,
        figure_attribute: str,
        canvas_attribute: str,
    ) -> None:
        canvas = getattr(self, canvas_attribute)
        if canvas is not None:
            canvas.get_tk_widget().destroy()
            setattr(self, canvas_attribute, None)
        figure = getattr(self, figure_attribute)
        if figure is not None:
            plt.close(figure)
            setattr(self, figure_attribute, None)
        frame.update_idletasks()

    def _embed_figure(
        self,
        frame: ttk.Frame,
        figure: Figure,
        figure_attribute: str,
        canvas_attribute: str,
    ) -> None:
        self._clear_figure(frame, figure_attribute, canvas_attribute)
        canvas = FigureCanvasTkAgg(figure, master=frame)
        canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")
        frame.update_idletasks()
        canvas.draw()
        setattr(self, figure_attribute, figure)
        setattr(self, canvas_attribute, canvas)

    def _show_error(self, error: ValueError) -> None:
        messagebox.showerror("Invalid input", str(error), parent=self.root)

    def run_basic_simulation(self) -> None:
        try:
            result = calculate_simulation(
                self.basic_speed_var.get(),
                self.basic_angle_var.get(),
                self.basic_gravity_var.get(),
            )
        except ValueError as error:
            self._show_error(error)
            return

        self._set_basic_results(result, self)
        figure, _ = plot_trajectory(
            result.times,
            result.x_values,
            result.y_values,
            peak_x=result.range_value / 2,
            peak_y=result.max_height,
            figure=Figure(figsize=(7, 5), dpi=100),
        )
        self._embed_figure(
            self.basic_plot_frame,
            figure,
            "basic_figure",
            "basic_canvas",
        )
        self.figure = self.basic_figure
        self.canvas = self.basic_canvas

    def save_basic_plot(self) -> None:
        self._save_figure(self.basic_figure, "projectile_trajectory.png")

    def reset_basic(self) -> None:
        self.basic_preset_var.set("Earth")
        self.basic_speed_var.set("20")
        self.basic_angle_var.set("45")
        self.basic_gravity_var.set("9.81")
        for variable in (
            self.basic_max_height_var,
            self.basic_range_var,
            self.basic_time_var,
            self.basic_peak_time_var,
            self.basic_horizontal_velocity_var,
            self.basic_vertical_velocity_var,
        ):
            variable.set("-")
        self._clear_figure(self.basic_plot_frame, "basic_figure", "basic_canvas")
        self.figure = None
        self.canvas = None

    def run_angle_comparison(self) -> None:
        try:
            results = calculate_angle_comparison(
                self.compare_speed_var.get(),
                self.compare_angles_var.get(),
                self.compare_gravity_var.get(),
            )
        except ValueError as error:
            self._show_error(error)
            return

        for row in self.compare_tree.get_children():
            self.compare_tree.delete(row)
        trajectories = []
        for result in results:
            self.compare_tree.insert(
                "",
                "end",
                values=(
                    f"{result.theta_deg:g}°",
                    f"{result.max_height:.2f} m",
                    f"{result.range_value:.2f} m",
                    f"{result.flight_time:.2f} s",
                ),
            )
            trajectories.append(
                (f"{result.theta_deg:g}°", result.x_values, result.y_values)
            )

        figure, _ = plot_comparison(
            trajectories,
            figure=Figure(figsize=(7, 5), dpi=100),
        )
        self._embed_figure(
            self.compare_plot_frame,
            figure,
            "compare_figure",
            "compare_canvas",
        )

    def save_compare_plot(self) -> None:
        self._save_figure(self.compare_figure, "angle_comparison.png")

    def reset_compare(self) -> None:
        self.compare_preset_var.set("Earth")
        self.compare_speed_var.set("20")
        self.compare_gravity_var.set("9.81")
        self.compare_angles_var.set(DEFAULT_COMPARE_ANGLES)
        for row in self.compare_tree.get_children():
            self.compare_tree.delete(row)
        self._clear_figure(self.compare_plot_frame, "compare_figure", "compare_canvas")

    def start_animation(self) -> None:
        try:
            result = calculate_simulation(
                self.animation_speed_var.get(),
                self.animation_angle_var.get(),
                self.animation_gravity_var.get(),
            )
        except ValueError as error:
            self._show_error(error)
            return

        self.stop_animation()
        figure, axes = plot_trajectory(
            result.times,
            result.x_values,
            result.y_values,
            peak_x=result.range_value / 2,
            peak_y=result.max_height,
            figure=Figure(figsize=(7, 5), dpi=100),
        )
        x_min, x_max = float(np.min(result.x_values)), float(np.max(result.x_values))
        y_min, y_max = float(np.min(result.y_values)), float(np.max(result.y_values))
        x_margin = max((x_max - x_min) * 0.08, 1.0)
        y_margin = max((y_max - y_min) * 0.08, 1.0)
        axes.set_xlim(x_min - x_margin, x_max + x_margin)
        axes.set_ylim(y_min - y_margin, y_max + y_margin)

        point, = axes.plot(
            [result.x_values[0]],
            [result.y_values[0]],
            marker="o",
            color="darkorange",
            markersize=8,
            label="Projectile",
        )
        trail, = axes.plot([], [], color="darkorange", linewidth=2)
        axes.legend()

        self._embed_figure(
            self.animation_plot_frame,
            figure,
            "animation_figure",
            "animation_canvas",
        )

        def update(frame: int):
            point.set_data([result.x_values[frame]], [result.y_values[frame]])
            trail.set_data(result.x_values[: frame + 1], result.y_values[: frame + 1])
            return point, trail

        self.animation = FuncAnimation(
            figure,
            update,
            frames=len(result.times),
            interval=20,
            repeat=False,
        )
        self.animation_canvas.draw()

    def stop_animation(self) -> None:
        if self.animation is not None:
            if self.animation.event_source is not None:
                self.animation.event_source.stop()
            self.animation = None

    def reset_animation(self) -> None:
        self.stop_animation()
        self.animation_preset_var.set("Earth")
        self.animation_speed_var.set("20")
        self.animation_angle_var.set("45")
        self.animation_gravity_var.set("9.81")
        self._clear_figure(
            self.animation_plot_frame,
            "animation_figure",
            "animation_canvas",
        )

    def run_wind_drag_simulation(self) -> None:
        try:
            result = calculate_wind_drag_simulation(
                self.wind_speed_var.get(),
                self.wind_angle_var.get(),
                self.wind_gravity_var.get(),
                self.wind_value_var.get(),
                self.drag_value_var.get(),
            )
        except ValueError as error:
            self._show_error(error)
            return

        self.wind_max_height_var.set(f"{result.max_height:.2f} m")
        self.wind_range_var.set(f"{result.range_value:.2f} m")
        self.wind_time_var.set(f"{result.flight_time:.2f} s")
        figure, _ = plot_trajectory(
            result.times,
            result.x_values,
            result.y_values,
            figure=Figure(figsize=(7, 5), dpi=100),
        )
        self._embed_figure(
            self.wind_plot_frame,
            figure,
            "wind_figure",
            "wind_canvas",
        )

    def save_wind_plot(self) -> None:
        self._save_figure(self.wind_figure, "wind_drag_trajectory.png")

    def reset_wind_drag(self) -> None:
        self.wind_preset_var.set("Earth")
        self.wind_speed_var.set("20")
        self.wind_angle_var.set("45")
        self.wind_gravity_var.set("9.81")
        self.wind_value_var.set("0")
        self.drag_value_var.set(str(DEFAULT_DRAG_COEFFICIENT))
        self.wind_max_height_var.set("-")
        self.wind_range_var.set("-")
        self.wind_time_var.set("-")
        self._clear_figure(self.wind_plot_frame, "wind_figure", "wind_canvas")

    def _save_figure(self, figure: Figure | None, default_name: str) -> None:
        if figure is None:
            messagebox.showinfo(
                "No plot",
                "Run a simulation before saving a plot.",
                parent=self.root,
            )
            return
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save plot",
            defaultextension=".png",
            initialfile=default_name,
            filetypes=[("PNG image", "*.png"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            figure.savefig(path, dpi=150)
        except OSError as error:
            messagebox.showerror("Could not save plot", str(error), parent=self.root)

    def close(self, destroy_root: bool = True) -> None:
        """Release animations and embedded figures before closing the window."""
        self.stop_animation()
        self._clear_figure(self.basic_plot_frame, "basic_figure", "basic_canvas")
        self._clear_figure(self.compare_plot_frame, "compare_figure", "compare_canvas")
        self._clear_figure(
            self.animation_plot_frame,
            "animation_figure",
            "animation_canvas",
        )
        self._clear_figure(self.wind_plot_frame, "wind_figure", "wind_canvas")
        if destroy_root:
            self.root.destroy()
        else:
            self.notebook.destroy()

    # Backward-compatible Basic Simulation methods.
    def run_simulation(self) -> None:
        self.run_basic_simulation()

    def reset(self) -> None:
        self.reset_basic()


def create_app(root: tk.Tk) -> ProjectileMotionApp:
    """Create the four-tab application without starting the event loop."""
    return ProjectileMotionApp(root)


def main() -> None:
    root = tk.Tk()
    create_app(root)
    root.mainloop()


if __name__ == "__main__":
    main()
