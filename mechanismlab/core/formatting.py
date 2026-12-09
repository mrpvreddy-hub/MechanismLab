"""Plain-text formatting for engineering readouts."""

from __future__ import annotations


def fmt(value: float, digits: int = 4) -> str:
    """Format a number without trailing zeros."""
    if abs(value - round(value)) < 10 ** (-(digits + 1)):
        return str(int(round(value)))
    text = f"{value:.{digits}f}".rstrip("0").rstrip(".")
    return text if text not in {"", "-"} else "0"


def wrap_degrees(angle: float) -> float:
    """Wrap a degree measure into the half-open interval [0, 360)."""
    wrapped = angle % 360.0
    if wrapped < 0:
        wrapped += 360.0
    return wrapped
