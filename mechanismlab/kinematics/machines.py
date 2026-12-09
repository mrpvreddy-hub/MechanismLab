"""Closed-form positions for the remaining Unit I mechanisms.

Each function is the geometry used by the animation. Callers differentiate a
position numerically only in the tests; the values returned here are analytical.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from mechanismlab.core.exceptions import ConfigurationError


def _unit(x: float, y: float) -> tuple[float, float, float]:
    length = math.hypot(x, y)
    if length < 1e-9:
        raise ConfigurationError("A link length used as a direction has collapsed to zero.")
    return x / length, y / length, length


@dataclass
class LeverResult:
    pin_x: float
    pin_y: float
    tip_x: float
    tip_y: float
    angle: float
    omega: float
    message: str


def slotted_lever(crank: float, centre: float, lever: float, theta: float, omega: float) -> LeverResult:
    """Crank at the origin, lever pivot at (centre, 0). Requires crank < centre."""
    if crank <= 0 or centre <= 0 or lever <= 0:
        raise ConfigurationError("Crank, centre distance and lever length must be positive.")
    if crank >= centre:
        raise ConfigurationError(
            "This is not a crank and slotted lever: the crank is not shorter than the centre distance."
        )
    pin_x = crank * math.cos(theta)
    pin_y = crank * math.sin(theta)
    ux, uy, reach = _unit(pin_x - centre, pin_y)
    # The shaper lever extends on the side of the pivot opposite the crank pin.
    tip_x = centre - lever * ux
    tip_y = -lever * uy
    # ψ = atan2(r sin θ, r cos θ − d), dψ/dθ = r (r − d cos θ) / p²
    reach_sq = reach * reach
    dpsi = crank * (crank - centre * math.cos(theta)) / reach_sq
    return LeverResult(
        pin_x, pin_y, tip_x, tip_y, math.atan2(pin_y, pin_x - centre), dpsi * omega,
        "The lever centre-line is the line from the fixed pivot through the crank pin.",
    )


@dataclass
class WhitworthResult:
    pin_x: float
    pin_y: float
    arm_x: float
    arm_y: float
    ram_x: float
    arm_angle: float
    arm_omega: float
    ram_v: float
    ram_a: float
    message: str


def whitworth(
    crank: float, centre: float, rod: float, theta: float, omega: float, arm: float | None = None
) -> WhitworthResult:
    """Driving crank about the origin. The slotted arm is pivoted at (centre, 0).

    The arm length equals the driving crank unless ``arm`` is given. The ram
    slides on the line y = centre, offset from the line of the fixed centres,
    and the connecting rod has length ``rod``. Dead centres are the crank angles
    at which the ram velocity is zero; they are not assumed to be 180° apart.
    """
    if min(crank, centre, rod) <= 0:
        raise ConfigurationError("Whitworth lengths must be positive.")
    if crank <= centre:
        raise ConfigurationError(
            "Whitworth requires the driving-crank circle to enclose the second fixed centre (r > d)."
        )
    arm_length = crank if arm is None else arm
    pin_x = crank * math.cos(theta)
    pin_y = crank * math.sin(theta)
    ux, uy, reach = _unit(pin_x - centre, pin_y)
    arm_x = centre + arm_length * ux
    arm_y = arm_length * uy
    guide_y = centre
    gap = guide_y - arm_y
    if abs(gap) > rod + 1e-8:
        raise ConfigurationError("The connecting rod cannot reach the ram guide at this angle.")
    under = rod * rod - gap * gap
    if under < 0:
        under = 0.0
    ram_x = arm_x + math.sqrt(under)
    dpsi = crank * (crank - centre * math.cos(theta)) / (reach * reach)
    arm_omega = dpsi * omega
    # Ram velocity and acceleration by differentiating the closure with the known arm rate.
    # B = (d + q cos ψ, q sin ψ), S = (s, h), (s − Bx)² + (h − By)² = rod²
    # s = Bx + sqrt(rod² − (h − By)²), with the root on the positive side of the arm.
    psi = math.atan2(uy, ux)
    q = arm_length
    by = q * math.sin(psi)
    # ds/dψ from the expression above, then × dψ/dt.
    root = math.sqrt(under) if under > 0 else 0.0
    d_bx = -q * math.sin(psi)
    d_by = q * math.cos(psi)
    if root < 1e-9:
        ram_v = d_bx * arm_omega
        ram_a = 0.0
    else:
        ds_dpsi = d_bx + (gap * d_by) / root
        ram_v = ds_dpsi * arm_omega
        # Second derivative is checked against a finite difference in the tests.
        # The analytical second derivative of s(ψ(θ(t))):
        d2_bx = -q * math.cos(psi)
        d2_by = -q * math.sin(psi)
        d_root = (gap * d_by) / root
        d2s_dpsi2 = d2_bx + (
            (d_by * d_by + gap * d2_by) * root - gap * d_by * d_root
        ) / (root * root)
        # α_arm from d(dψ/dθ)/dθ * ω² since α_crank = 0 and dψ/dt = (dψ/dθ) ω
        # dψ/dθ = r (r − d cos θ) / p², p² = r² + d² − 2 r d cos θ
        # Numerical α is not required for the position. Provide ram_a from the chain rule
        # using a differentiated dψ that is exact.
        p2 = reach * reach
        # d/dθ [r (r − d cos θ) / p²]
        num = crank * (crank - centre * math.cos(theta))
        dnum = crank * centre * math.sin(theta)
        dp2 = 2.0 * crank * centre * math.sin(theta)
        d2psi = (dnum * p2 - num * dp2) / (p2 * p2)
        alpha_arm = d2psi * omega * omega
        ram_a = d2s_dpsi2 * arm_omega * arm_omega + ds_dpsi * alpha_arm
    return WhitworthResult(
        pin_x, pin_y, arm_x, arm_y, ram_x, psi, arm_omega, ram_v, ram_a,
        "Whitworth: the second fixed centre lies inside the driving-crank circle. "
        "The ram guide is offset from that centre by the centre distance.",
    )


def whitworth_time_ratio(crank: float, centre: float, rod: float) -> tuple[float, float, float]:
    """Time ratio of the offset Whitworth ram, from the crank angles where ram velocity is zero.

    Returns (forward/return, return degrees, forward degrees). The shorter crank
    travel between the two dead centres is the return. This is not the slotted-lever formula.
    """
    omega = 1.0

    def velocity(angle: float) -> float:
        return whitworth(crank, centre, rod, angle, omega).ram_v

    zeros: list[float] = []
    samples = 720
    step = 2.0 * math.pi / samples
    previous_angle = 0.0
    previous = velocity(0.0)
    for index in range(1, samples + 1):
        angle = step * index
        current = velocity(angle if index < samples else 0.0)
        if previous == 0.0 or previous * current < 0.0:
            lo, hi = previous_angle, angle
            left = previous
            for _ in range(40):
                mid = 0.5 * (lo + hi)
                mid_v = velocity(mid % (2.0 * math.pi))
                if left * mid_v <= 0.0:
                    hi = mid
                else:
                    lo = mid
                    left = mid_v
            root = (0.5 * (lo + hi)) % (2.0 * math.pi)
            if not zeros or min(abs(root - item) for item in zeros) > 0.05:
                zeros.append(root)
        previous_angle = angle
        previous = current
    if len(zeros) < 2:
        raise ConfigurationError("The Whitworth ram did not show two dead centres in one revolution.")
    first, second = sorted(zeros[:2])
    span = second - first
    return_rad = min(span, 2.0 * math.pi - span)
    forward_rad = 2.0 * math.pi - return_rad
    return forward_rad / return_rad, math.degrees(return_rad), math.degrees(forward_rad)


def elliptical_trammel(semi_a: float, semi_b: float, theta: float, omega: float) -> dict:
    """Bar endpoints slide on the two axes. The tracer is at (a cos θ, b sin θ)."""
    if semi_a <= 0 or semi_b <= 0:
        raise ConfigurationError("Both trammel distances must be positive.")
    length = semi_a + semi_b
    slider_x = (length * math.cos(theta), 0.0)
    slider_y = (0.0, length * math.sin(theta))
    tracer = (semi_a * math.cos(theta), semi_b * math.sin(theta))
    vx = -semi_a * math.sin(theta) * omega
    vy = semi_b * math.cos(theta) * omega
    ax = -semi_a * math.cos(theta) * omega * omega
    ay = -semi_b * math.sin(theta) * omega * omega
    return {
        "slider_x": slider_x,
        "slider_y": slider_y,
        "tracer": tracer,
        "v": (vx, vy),
        "a": (ax, ay),
        "message": "Trammel: x = a cos θ, y = b sin θ, so x²/a² + y²/b² = 1.",
    }


def scotch_yoke(radius: float, theta: float, omega: float) -> dict:
    """Yoke displacement x = r sin θ, as stated for this mechanism."""
    if radius <= 0:
        raise ConfigurationError("The crank radius must be positive.")
    x = radius * math.sin(theta)
    v = radius * omega * math.cos(theta)
    a = -radius * omega * omega * math.sin(theta)
    return {
        "pin": (radius * math.cos(theta), radius * math.sin(theta)),
        "yoke_x": x,
        "v": v,
        "a": a,
        "message": "Scotch yoke: x = r sin θ, v = r Ω cos θ, a = −r Ω² sin θ.",
    }


def oldham(offset: float, disc: float, theta: float, omega: float) -> dict:
    """Disc centre (e cos²θ, e cos θ sin θ) moves on a circle of diameter e."""
    if offset <= 0 or disc <= 0:
        raise ConfigurationError("Offset and disc diameter must be positive.")
    cx = offset * math.cos(theta) ** 2
    cy = offset * math.cos(theta) * math.sin(theta)
    # d/dt cos²θ = 2 cos θ (−sin θ) ω
    vx = offset * 2.0 * math.cos(theta) * (-math.sin(theta)) * omega
    vy = offset * (math.cos(theta) ** 2 - math.sin(theta) ** 2) * omega
    return {
        "centre": (cx, cy),
        "v": (vx, vy),
        "output_angle": theta,
        "output_omega": omega,
        "message": (
            "Oldham: both shafts have the same angle. The disc centre lies on the circle "
            "of diameter equal to the shaft offset, centred halfway between the shafts."
        ),
    }


def oscillating_cylinder(crank: float, trunnion: float, barrel: float, theta: float, omega: float) -> dict:
    """Crank at the origin, trunnion at (trunnion, 0). The piston pin is the crank pin."""
    if min(crank, trunnion, barrel) <= 0:
        raise ConfigurationError("Crank, trunnion distance and barrel length must be positive.")
    pin_x = crank * math.cos(theta)
    pin_y = crank * math.sin(theta)
    dx = pin_x - trunnion
    dy = pin_y
    distance = math.hypot(dx, dy)
    if distance < 1e-9:
        raise ConfigurationError("The crank pin is on the trunnion.")
    angle = math.atan2(dy, dx)
    # d/dt of the angle of the cylinder, by the same derivative as the slotted lever.
    dpsi = crank * (crank - trunnion * math.cos(theta)) / (distance * distance)
    radial_v = (dx * (-crank * math.sin(theta)) + dy * (crank * math.cos(theta))) * omega / distance
    inside = distance <= barrel + 1e-6
    return {
        "pin": (pin_x, pin_y),
        "distance": distance,
        "angle": angle,
        "omega": dpsi * omega,
        "radial_v": radial_v,
        "inside": inside,
        "message": (
            "Oscillating cylinder: the piston pin is the crank pin, so the cylinder axis is the line "
            "from the trunnion to that pin."
            + ("" if inside else " The pin is beyond the drawn barrel.")
        ),
    }


def rotary_engine(crank: float, rod: float, cylinders: int, theta: float, omega: float) -> dict:
    """Fixed crank pin at (crank, 0). Cylinder i is at angle θ + 2π i/n."""
    if crank <= 0 or rod <= 0:
        raise ConfigurationError("Crank and connecting-rod lengths must be positive.")
    if crank >= rod:
        raise ConfigurationError("Each cylinder needs a connecting rod longer than the fixed crank.")
    count = max(1, int(cylinders))
    pistons = []
    for index in range(count):
        angle = theta + 2.0 * math.pi * index / count
        sin_phi = (crank / rod) * math.sin(angle)
        cos_phi = math.sqrt(max(0.0, 1.0 - sin_phi * sin_phi))
        distance = crank * math.cos(angle) + rod * cos_phi
        pistons.append((distance * math.cos(angle), distance * math.sin(angle), distance, angle))
    # The first cylinder uses the same closure as the inline slider-crank.
    first = analyse_first(crank, rod, theta, omega)
    return {
        "pistons": pistons,
        "slider_v": first[0],
        "slider_a": first[1],
        "message": (
            "Rotary engine: the crank pin is fixed. Each piston distance from the shaft centre is "
            "r cos δ + √(l² − r² sin² δ), with δ the cylinder angle measured from the crank."
        ),
    }


def analyse_first(crank: float, rod: float, theta: float, omega: float) -> tuple[float, float]:
    """Radial speed and acceleration of the cylinder that is at angle ``theta``."""
    from mechanismlab.kinematics.slider_crank import analyse_slider_crank

    solved = analyse_slider_crank(crank, rod, theta, omega)
    return solved.slider_v, solved.slider_a
