"""Four-bar position, velocity and acceleration from the vector loop.

O2 is the origin and O4 is (d, 0). The crank angle is measured from the
positive x-axis. Link lengths are crank a, coupler b, output c and frame d.

An open parallelogram (equal opposite sides, locomotive coupling rod) is solved
directly so the two cranks stay parallel. Every other assembly uses the law of
cosines. The branch is fixed: the output link is placed on the positive side of
the directed line from O4 to the crank pin. That choice does not flip as the
crank turns.

Angular rates come from the differentiated loop. At a change point the
coefficient matrix is singular and the rates are left undefined.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from mechanismlab.core.exceptions import ConfigurationError


@dataclass
class FourBarResult:
    ax: float
    ay: float
    bx: float
    by: float
    theta2: float
    theta3: float
    theta4: float
    omega2: float
    omega3: float | None
    omega4: float | None
    alpha3: float | None
    alpha4: float | None
    transmission_deg: float
    singular: bool
    message: str


def _clamp(value: float) -> float:
    return max(-1.0, min(1.0, value))


def _solve(a11: float, a12: float, a21: float, a22: float, b1: float, b2: float) -> tuple[float, float] | None:
    det = a11 * a22 - a12 * a21
    if abs(det) < 1e-8:
        return None
    return (b1 * a22 - a12 * b2) / det, (a11 * b2 - b1 * a21) / det


def analyse_four_bar(
    crank: float,
    coupler: float,
    output: float,
    fixed: float,
    theta: float,
    omega: float,
) -> FourBarResult:
    """Solve one position. ``omega`` is the signed crank speed. Crank acceleration is zero."""
    if min(crank, coupler, output, fixed) <= 0:
        raise ConfigurationError("Every four-bar length must be positive.")
    ax = crank * math.cos(theta)
    ay = crank * math.sin(theta)
    if abs(crank - output) <= 1e-4 and abs(coupler - fixed) <= 1e-4:
        return _parallelogram(crank, fixed, theta, omega, ax, ay)
    fx = ax - fixed
    fy = ay
    reach = math.hypot(fx, fy)
    if reach < 1e-9:
        raise ConfigurationError("The crank pin has fallen on the output pivot.")
    cos_beta = (reach * reach + output * output - coupler * coupler) / (2.0 * reach * output)
    if abs(cos_beta) > 1.0 + 1e-8:
        raise ConfigurationError(
            "The four-bar cannot be assembled at this crank angle. "
            "The output link cannot reach the crank pin."
        )
    beta = math.acos(_clamp(cos_beta))
    psi = math.atan2(fy, fx)
    theta4 = psi + beta
    bx = fixed + output * math.cos(theta4)
    by = output * math.sin(theta4)
    theta3 = math.atan2(by - ay, bx - ax)
    transmission = _transmission(ax, ay, bx, by, fixed)
    omega3, omega4, alpha3, alpha4, singular = _rates(
        crank, coupler, output, theta, theta3, theta4, omega
    )
    message = "Four-bar vector loop."
    if singular:
        message = (
            "Change point: the coupler and the output link are colinear, "
            "so the angular velocities are not determined by the position alone."
        )
    return FourBarResult(
        ax, ay, bx, by, theta, theta3, theta4, omega, omega3, omega4, alpha3, alpha4,
        transmission, singular, message,
    )


def _parallelogram(crank: float, fixed: float, theta: float, omega: float, ax: float, ay: float) -> FourBarResult:
    """Open parallelogram: both cranks equal and parallel, coupler parallel to the frame."""
    bx = fixed + ax
    by = ay
    theta3 = 0.0
    theta4 = theta
    # Coupler is horizontal, so the angle between coupler and output is the output angle.
    transmission = _transmission(ax, ay, bx, by, fixed)
    return FourBarResult(
        ax, ay, bx, by, theta, theta3, theta4, omega, 0.0, omega, 0.0, 0.0,
        transmission, False,
        "Open parallelogram: the cranks stay parallel and the coupler stays parallel to the frame.",
    )


def _transmission(ax: float, ay: float, bx: float, by: float, fixed: float) -> float:
    v1x, v1y = ax - bx, ay - by
    v2x, v2y = fixed - bx, -by
    n1 = math.hypot(v1x, v1y)
    n2 = math.hypot(v2x, v2y)
    if n1 < 1e-9 or n2 < 1e-9:
        return 0.0
    cos_mu = _clamp((v1x * v2x + v1y * v2y) / (n1 * n2))
    return math.degrees(math.acos(cos_mu))


def _rates(a, b, c, theta2, theta3, theta4, omega2):
    # a ω2 exp(iθ2) + b ω3 exp(iθ3) − c ω4 exp(iθ4) = 0
    row = _solve(
        b * math.cos(theta3), -c * math.cos(theta4),
        b * math.sin(theta3), -c * math.sin(theta4),
        -a * omega2 * math.cos(theta2),
        -a * omega2 * math.sin(theta2),
    )
    if row is None:
        return None, None, None, None, True
    omega3, omega4 = row
    # Acceleration with α2 = 0. The known terms are the normal accelerations.
    acc = _solve(
        b * math.cos(theta3), -c * math.cos(theta4),
        b * math.sin(theta3), -c * math.sin(theta4),
        a * omega2 * omega2 * math.sin(theta2) + b * omega3 * omega3 * math.sin(theta3) - c * omega4 * omega4 * math.sin(theta4),
        -a * omega2 * omega2 * math.cos(theta2) - b * omega3 * omega3 * math.cos(theta3) + c * omega4 * omega4 * math.cos(theta4),
    )
    if acc is None:
        return omega3, omega4, None, None, True
    return omega3, omega4, acc[0], acc[1], False


def coupler_point(result: FourBarResult, fraction: float) -> tuple[float, float]:
    """Point that divides the coupler, 0 at the crank pin and 1 at the output pin."""
    return (
        result.ax + fraction * (result.bx - result.ax),
        result.ay + fraction * (result.by - result.ay),
    )


def line_intersection(
    x1: float, y1: float, x2: float, y2: float, x3: float, y3: float, x4: float, y4: float
) -> tuple[float, float] | None:
    """Intersection of the line through the first two points with the line through the last two."""
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-9:
        return None
    factor = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return x1 + factor * (x2 - x1), y1 + factor * (y2 - y1)


def instantaneous_centres(result: FourBarResult, fixed: float) -> tuple[tuple[float, float] | None, tuple[float, float] | None]:
    """I13 from the side links and I24 from the coupler and the frame, by Kennedy's theorem."""
    i13 = line_intersection(0.0, 0.0, result.ax, result.ay, fixed, 0.0, result.bx, result.by)
    i24 = line_intersection(result.ax, result.ay, result.bx, result.by, 0.0, 0.0, fixed, 0.0)
    return i13, i24


def body_point_velocity(result: FourBarResult, px: float, py: float) -> tuple[float, float] | None:
    """Velocity of a point fixed in the coupler: v_A + ω3 × r_point/A."""
    if result.omega3 is None:
        return None
    rx, ry = px - result.ax, py - result.ay
    vx = -result.omega2 * result.ay - result.omega3 * ry
    vy = result.omega2 * result.ax + result.omega3 * rx
    return vx, vy


def coupler_point_velocity(result: FourBarResult, fraction: float) -> tuple[float, float] | None:
    """Velocity of a point that divides the coupler, 0 at A and 1 at B."""
    px, py = coupler_point(result, fraction)
    return body_point_velocity(result, px, py)
