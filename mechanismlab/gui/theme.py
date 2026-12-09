"""Theme colours shared by the stylesheet and the drawn mechanism."""

from __future__ import annotations

from dataclasses import dataclass

from mechanismlab.core.paths import STYLE_DIR


@dataclass(frozen=True)
class ThemeColors:
    name: str
    scene: str
    ink: str
    muted: str
    ground: str
    input_link: str
    coupler: str
    output_link: str
    pivot: str
    moving: str
    velocity: str
    acceleration: str
    trajectory: str
    axis: str
    accent: str
    warning: str


LIGHT = ThemeColors(
    "light", "#F7F9FB", "#1C2833", "#5C6B76", "#4B5563",
    "#0F4C81", "#0F766E", "#9A3412", "#1C2833", "#C2410C",
    "#1D4ED8", "#B45309", "#0F766E", "#94A3B8", "#0E7490", "#9A6700",
)
DARK = ThemeColors(
    "dark", "#1C242C", "#E7EEF4", "#9AABBA", "#CBD5E1",
    "#7DD3FC", "#5EEAD4", "#FDBA74", "#F8FAFC", "#FB923C",
    "#93C5FD", "#FCD34D", "#5EEAD4", "#64748B", "#2DD4BF", "#FBBF24",
)


def colors_for(name: str) -> ThemeColors:
    return DARK if name == "dark" else LIGHT


def load_stylesheet(name: str) -> str:
    path = STYLE_DIR / f"{name}.qss"
    return path.read_text(encoding="utf-8")
