import pytest

import main
from main import parse_float, validate_inputs


def test_parse_float_uses_default_for_blank_input():
    assert parse_float("   ", default=20) == 20


def test_parse_float_converts_numeric_text():
    assert parse_float("12.5", default=20) == pytest.approx(12.5)


def test_parse_float_rejects_non_numeric_text():
    with pytest.raises(ValueError, match="number"):
        parse_float("twenty", default=20)


def test_print_intro_contains_program_name_and_description(capsys):
    main._print_intro()

    output = capsys.readouterr().out
    assert "Projectile Motion Simulator" in output
    assert "projectile" in output.lower()


def test_main_prints_intro_before_prompt_and_passes_analytical_peak(monkeypatch):
    import plot as plot_module

    events = []
    plot_call = {}

    monkeypatch.setattr(main, "_print_intro", lambda: events.append("intro"))
    monkeypatch.setattr(
        main,
        "_prompt_inputs",
        lambda: events.append("prompt") or (20, 45, 9.81),
    )
    monkeypatch.setattr(main, "calculate_flight_time", lambda *args: 2.88)
    monkeypatch.setattr(main, "calculate_max_height", lambda *args: 10.19)
    monkeypatch.setattr(main, "calculate_range", lambda *args: 40.77)
    monkeypatch.setattr(
        main,
        "calculate_trajectory",
        lambda *args: ([], [], []),
    )

    def record_plot(*args, **kwargs):
        plot_call.update(kwargs)

    monkeypatch.setattr(plot_module, "plot_trajectory", record_plot)
    monkeypatch.setattr(plot_module, "show_plot", lambda: None)

    main.main()

    assert events == ["intro", "prompt"]
    assert plot_call["peak_x"] == pytest.approx(40.77 / 2)
    assert plot_call["peak_y"] == pytest.approx(10.19)


def test_validate_inputs_delegates_to_projectile(monkeypatch):
    calls = []

    def record_validation(*args):
        calls.append(args)

    monkeypatch.setattr(main.projectile, "validate_inputs", record_validation)

    main.validate_inputs(20, 45, 9.81)

    assert calls == [(20, 45, 9.81)]


@pytest.mark.parametrize(
    "values",
    [(0, 45, 9.81), (-1, 45, 9.81), (20, -1, 9.81), (20, 91, 9.81), (20, 45, 0)],
)
def test_validate_inputs_rejects_invalid_values(values):
    with pytest.raises(ValueError):
        validate_inputs(*values)


@pytest.mark.parametrize("theta_deg", [0, 90])
def test_validate_inputs_accepts_boundary_angles(theta_deg):
    validate_inputs(20, theta_deg, 9.81)
