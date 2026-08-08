import pytest

from presets import get_preset, preset_names


def test_preset_names_are_ordered_with_earth_first():
    assert preset_names() == ("Earth", "Moon", "Mars")


@pytest.mark.parametrize(
    "name,gravity",
    [("Earth", 9.81), ("Moon", 1.62), ("Mars", 3.71)],
)
def test_preset_gravity_values(name, gravity):
    preset = get_preset(name)

    assert preset.name == name
    assert preset.gravity == pytest.approx(gravity)
    assert preset.description


def test_unknown_preset_is_rejected():
    with pytest.raises(ValueError, match="Unknown preset"):
        get_preset("Jupiter")
