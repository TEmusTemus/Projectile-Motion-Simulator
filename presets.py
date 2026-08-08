"""Planet presets used by the graphical projectile simulator."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Preset:
    """A named gravitational environment."""

    name: str
    gravity: float
    description: str


PRESETS: dict[str, Preset] = {
    "Earth": Preset("Earth", 9.81, "Earth surface gravity"),
    "Moon": Preset("Moon", 1.62, "Moon surface gravity"),
    "Mars": Preset("Mars", 3.71, "Mars surface gravity"),
}


def preset_names() -> tuple[str, ...]:
    """Return preset names in the order shown by the GUI."""
    return tuple(PRESETS)


def get_preset(name: str) -> Preset:
    """Return a named preset or raise a clear error for an unknown name."""
    try:
        return PRESETS[name]
    except KeyError as error:
        raise ValueError(f"Unknown preset: {name}") from error
