"""Inline slider-crank. The crank centre is the origin and the slider runs on the x-axis.

θ = 0 places the crank on the positive x-axis, which is the outer dead centre:
the slider is then at r + l. The connecting-rod angle φ is measured from the
positive x-axis and uses the assembly with cos φ ≥ 0.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from mechanismlab.core.exceptions import ConfigurationError
from mechanismlab.geometry.circles import circle_intersections


@dataclass
class KleinFigure:
    """Points of Klein's velocity triangle and acceleration chord, in millimetres."""

    foot: tuple[float, float]
    left: tuple[float, float] | None
    right: tuple[float, float] | None
    stroke_point: tuple[float, float] | None
    singular: bool


@dataclass
class SliderCrankResult:
    slider_x: float
    pin_x: float
    pin_y: float
    phi: float
    omega_rod: float
    alpha_rod: float
    slider_v: float
    slider_a: float
    message: str


def analyse_slider_crank(crank: float, rod: float, theta: float, omega: float) -> SliderCrankResult:
    if crank <= 0 or rod <= 0:
        raise ConfigurationError("Crank and connecting-rod lengths must be positive.")
    if crank >= rod:
        raise ConfigurationError(
            "The crank must be shorter than the connecting rod for a full revolution of an inline slider-crank."
        )
    lam = crank / rod
    sin_phi = lam * math.sin(theta)
    cos_phi = math.sqrt(max(0.0, 1.0 - sin_phi * sin_phi))
    phi = math.atan2(sin_phi, cos_phi)
    pin_x = crank * math.cos(theta)
    pin_y = crank * math.sin(theta)
    slider_x = pin_x + rod * cos_phi
    # dφ/dθ = λ cos θ / cos φ
    dphi = lam * math.cos(theta) / cos_phi
    omega_rod = dphi * omega
    # d²φ/dθ²
    d_dphi = lam * (
        -math.sin(theta) * cos_phi - math.cos(theta) * (-math.sin(phi) * dphi)
    ) / (cos_phi * cos_phi)
    alpha_rod = d_dphi * omega * omega
    ds = -crank * math.sin(theta) - rod * math.sin(phi) * dphi
    d2s = -crank * math.cos(theta) - rod * (
        math.cos(phi) * dphi * dphi + math.sin(phi) * d_dphi
    )
    return SliderCrankResult(
        slider_x=slider_x,
        pin_x=pin_x,
        pin_y=pin_y,
        phi=phi,
        omega_rod=omega_rod,
        alpha_rod=alpha_rod,
        slider_v=ds * omega,
        slider_a=d2s * omega * omega,
        message=(
            "Inline slider-crank. θ = 0 is the outer dead centre. "
            "s = r cos θ + l cos φ, with sin φ = (r/l) sin θ."
        ),
    )


def klein_construction(result: SliderCrankResult) -> KleinFigure:
    """Klein's velocity triangle and acceleration chord, drawn on the mechanism.

    Extend the connecting rod to the perpendicular through the crank centre.
    A circle on that radius and a circle on the rod as diameter meet in a chord.
    The chord meets the line of stroke at N, and the piston acceleration is −ω² N
    when N is measured from the crank centre along the stroke.
    """
    pin = (result.pin_x, result.pin_y)
    slider = (result.slider_x, 0.0)
    span = pin[0] - slider[0]
    if abs(span) < 1e-8:
        raise ConfigurationError("The connecting rod is parallel to the perpendicular through the crank centre.")
    fraction = -slider[0] / span
    foot = (0.0, fraction * (pin[1] - slider[1]))
    radius = math.hypot(pin[0] - foot[0], pin[1] - foot[1])
    if radius < 1e-4:
        return KleinFigure(foot, None, None, None, True)
    midpoint = ((pin[0] + slider[0]) / 2.0, (pin[1] + slider[1]) / 2.0)
    rod = math.hypot(pin[0] - slider[0], pin[1] - slider[1])
    left, right = circle_intersections(pin[0], pin[1], radius, midpoint[0], midpoint[1], rod / 2.0)
    rise = right[1] - left[1]
    run = right[0] - left[0]
    if abs(rise) < 1e-8:
        return KleinFigure(foot, left, right, None, True)
    along = -left[1] / rise
    stroke_point = (left[0] + along * run, 0.0)
    return KleinFigure(foot, left, right, stroke_point, False)
