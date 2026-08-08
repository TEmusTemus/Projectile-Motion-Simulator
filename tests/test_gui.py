import tkinter as tk
import time

import pytest

import gui
from gui import calculate_simulation


def test_calculate_simulation_uses_defaults_for_blank_fields():
    result = calculate_simulation("", "", "")

    assert result.max_height == pytest.approx(10.1937, rel=1e-4)
    assert result.range_value == pytest.approx(40.774, rel=1e-4)
    assert result.flight_time == pytest.approx(2.883, rel=1e-4)
    assert len(result.times) == 200
    assert len(result.x_values) == 200
    assert len(result.y_values) == 200


def test_calculate_simulation_accepts_explicit_text_values():
    result = calculate_simulation("20", "45", "9.81")

    assert result.max_height == pytest.approx(10.1937, rel=1e-4)
    assert result.range_value == pytest.approx(40.774, rel=1e-4)
    assert result.flight_time == pytest.approx(2.883, rel=1e-4)


@pytest.mark.parametrize(
    "values",
    [
        ("fast", "45", "9.81"),
        ("0", "45", "9.81"),
        ("20", "91", "9.81"),
        ("20", "45", "0"),
    ],
)
def test_calculate_simulation_rejects_invalid_text_values(values):
    with pytest.raises(ValueError):
        calculate_simulation(*values)


@pytest.fixture(scope="module")
def tk_root():
    root = tk.Tk()
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def app(tk_root):
    application = gui.create_app(tk_root)
    yield application
    application.close(destroy_root=False)


def test_run_simulation_updates_results_and_embeds_plot(app):
    app.run_simulation()

    assert app.max_height_var.get() == "10.19 m"
    assert app.range_var.get() == "40.77 m"
    assert app.time_var.get() == "2.88 s"
    assert app.canvas is not None


def test_static_plot_is_redrawn_after_canvas_is_placed(app, monkeypatch):
    draw_managers = []
    original_draw = gui.FigureCanvasTkAgg.draw

    def record_draw(canvas, *args, **kwargs):
        original_draw(canvas, *args, **kwargs)
        draw_managers.append(canvas.get_tk_widget().winfo_manager())

    monkeypatch.setattr(gui.FigureCanvasTkAgg, "draw", record_draw)

    app.run_basic_simulation()

    assert draw_managers[-1] == "grid"


def test_reset_restores_defaults_and_clears_plot(app):
    app.run_simulation()
    app.speed_var.set("30")
    app.angle_var.set("60")
    app.reset()

    assert app.speed_var.get() == "20"
    assert app.angle_var.get() == "45"
    assert app.gravity_var.get() == "9.81"
    assert app.max_height_var.get() == "-"
    assert app.range_var.get() == "-"
    assert app.time_var.get() == "-"
    assert app.canvas is None


def test_app_exposes_four_english_mode_tabs(app):
    labels = [
        app.notebook.tab(tab_id, "text")
        for tab_id in app.notebook.tabs()
    ]

    assert labels == [
        "Basic Simulation",
        "Compare Angles",
        "Animation",
        "Wind & Air Resistance",
        "Help / About",
    ]


def test_presets_default_to_earth_and_update_gravity(app):
    assert app.basic_preset_var.get() == "Earth"
    assert app.compare_preset_var.get() == "Earth"
    assert app.animation_preset_var.get() == "Earth"
    assert app.wind_preset_var.get() == "Earth"

    app.basic_preset_combo.set("Moon")
    app.basic_preset_combo.event_generate("<<ComboboxSelected>>")
    app.root.update()

    assert app.basic_gravity_var.get() == "1.62"


def test_help_about_tab_contains_english_guidance(app):
    help_text = app.help_text.get("1.0", "end")

    assert "How to Use" in help_text
    assert "Basic Simulation" in help_text
    assert "Maximum height" in help_text


def test_animation_uses_tk_timer_and_updates_projectile(app):
    app.start_animation()

    assert type(app.animation.event_source).__name__ == "TimerTk"
    point_line = app.animation_figure.axes[0].lines[-2]
    trail_line = app.animation_figure.axes[0].lines[-1]
    initial_x = list(point_line.get_xdata())

    for _ in range(5):
        app.root.update()
        time.sleep(0.08)
        app.root.update()

    assert list(point_line.get_xdata()) != initial_x or len(trail_line.get_xdata()) > 1
