"""Hooke's joint, Coriolis acceleration on a rotating link, and steering geometry."""

from __future__ import annotations

import math

from mechanismlab.core.exceptions import ConfigurationError


def hooke_angle(theta: float, alpha: float) -> float:
    """Output angle φ with tan φ = cos α tan θ, keeping the correct quadrant."""
    return math.atan2(math.cos(alpha) * math.sin(theta), math.cos(theta))


def hooke_ratio(theta: float, alpha: float) -> float:
    """ω_output / ω_input = cos α / (1 − sin²α sin²θ)."""
    sin_a = math.sin(alpha)
    sin_t = math.sin(theta)
    denom = 1.0 - sin_a * sin_a * sin_t * sin_t
    if abs(denom) < 1e-12:
        raise ConfigurationError("The Hooke's joint speed ratio is undefined at this angle.")
    return math.cos(alpha) / denom


def hooke_inverse_angle(phi: float, alpha: float) -> float:
    """Input angle that a joint of shaft angle α would turn into ``phi``."""
    cos_a = math.cos(alpha)
    if abs(cos_a) < 1e-12:
        raise ConfigurationError("A shaft angle of 90° is outside the Hooke's joint model.")
    return math.atan2(math.sin(phi) / cos_a, math.cos(phi))


def double_hooke(theta: float, alpha1: float, alpha2: float, fork: float) -> tuple[float, float]:
    """Two joints. A fork of 90° makes the second joint undo the first.

    Another fork shifts the intermediate angle before that inverse map. Equal
    shaft angles and a 90° fork give an output angle equal to the input angle
    and a speed ratio of 1.
    """
    phi = hooke_angle(theta, alpha1)
    entering = phi if abs(fork - math.pi / 2.0) <= 1e-9 else phi + (fork - math.pi / 2.0)
    output = hooke_inverse_angle(entering, alpha2)
    forward = hooke_ratio(output, alpha2)
    if abs(forward) < 1e-12:
        raise ConfigurationError("The second Hooke's joint is at a singular speed ratio.")
    return output, hooke_ratio(theta, alpha1) / forward


def coriolis(theta: float, omega: float, radius: float, slide: float) -> dict:
    """Block on a link that rotates at constant ω. Relative acceleration along the link is zero.

    a_Coriolis = 2 ω × v_rel. With ω out of the page and v_rel along the link,
    the vector is 2 ω v_rel in the direction (−sin θ, cos θ).
    """
    ux, uy = math.cos(theta), math.sin(theta)
    px, py = radius * ux, radius * uy
    v_rel = (slide * ux, slide * uy)
    a_cor = (2.0 * omega * slide * (-uy), 2.0 * omega * slide * ux)
    a_cent = (-omega * omega * px, -omega * omega * py)
    return {
        "position": (px, py),
        "v_rel": v_rel,
        "a_cor": a_cor,
        "a_cent": a_cent,
        "magnitude": abs(2.0 * omega * slide),
        "message": "Coriolis acceleration has magnitude 2 ω v and is perpendicular to the rotating link.",
    }


def ideal_inner_angle(outer_deg: float, wheelbase: float, track: float) -> float:
    """Inner wheel angle, in degrees. θ is the outer angle and φ is the inner angle.

    Correct steering is cot θ − cot φ = c / b. The inner wheel therefore turns
    through the larger angle, and both wheels yaw the same way.
    """
    if wheelbase <= 0 or track <= 0:
        raise ConfigurationError("Wheelbase and track must be positive.")
    outer = math.radians(outer_deg)
    if abs(math.sin(outer)) < 1e-9:
        raise ConfigurationError("The outer wheel angle must not be zero.")
    cot_outer = math.cos(outer) / math.sin(outer)
    cot_inner = cot_outer - track / wheelbase
    if cot_inner <= 0:
        raise ConfigurationError("These dimensions do not give an inner angle below 90°.")
    return math.degrees(math.atan(1.0 / cot_inner))


def turning_radius(outer_deg: float, wheelbase: float, track: float) -> float:
    """Distance from the turn centre to the vehicle centreline, on the rear-axle line.

    The outer wheel's axle meets that line at wheelbase / tan θ beyond the outer
    king pin, so the centreline is half a track closer to the turn centre.
    """
    outer = math.radians(outer_deg)
    if abs(math.tan(outer)) < 1e-9:
        raise ConfigurationError("The outer wheel angle is too small to define a turn centre.")
    from_outer_pin = wheelbase / math.tan(outer)
    radius = from_outer_pin - track / 2.0
    if radius <= 0:
        raise ConfigurationError("The outer angle is too large for a turn centre beyond the inner wheel.")
    return radius


def steering_arm(side: float, angle_deg: float, wheelbase: float, track: float, arm: float) -> tuple[tuple[float, float], tuple[float, float]]:
    """King pin and arm end. side is +1 on the right and −1 on the left.

    Straight ahead, each arm points at the centre of the rear axle. A positive
    angle yaws the arm for a left turn.
    """
    king = (side * track / 2.0, wheelbase)
    base = math.atan2(-king[1], -king[0])
    angle = base + side * math.radians(angle_deg)
    end = (king[0] + arm * math.cos(angle), king[1] + arm * math.sin(angle))
    return king, end


def ackermann_arm_angle(outer_deg: float, wheelbase: float, track: float, arm: float) -> float:
    """Signed left-arm rotation, in degrees, that keeps the Ackermann track rod at its straight-ahead length."""
    return _ackermann_signed(outer_deg, wheelbase, track, arm)


def ackermann_inner(outer_deg: float, wheelbase: float, track: float, arm: float) -> float:
    """Inner wheel angle produced by the Ackermann four-bar, in degrees.

    The value is the magnitude of the left-arm rotation. It is compared with the
    correct-steering angle, which is larger than the outer angle.
    """
    return abs(ackermann_arm_angle(outer_deg, wheelbase, track, arm))


def _ackermann_signed(outer_deg: float, wheelbase: float, track: float, arm: float) -> float:
    """Inner angle produced by the Ackermann four-bar, in degrees.

    In the straight-ahead position each arm points at the centre of the rear axle.
    The track rod keeps its straight-ahead length. The outer arm is rotated by
    ``outer_deg`` and the inner arm angle is the assembly that preserves that length.
    """
    if arm <= 0:
        raise ConfigurationError("The Ackermann arm length must be positive.")
    # Rear-axle centre at (0, 0), front axle at y = wheelbase, king pins at x = ±track/2.
    # The right wheel is the outer wheel of a left turn.
    def arm_end(side: float, angle_deg: float) -> tuple[float, float]:
        return steering_arm(side, angle_deg, wheelbase, track, arm)[1]

    right_straight = arm_end(1.0, 0.0)
    left_straight = arm_end(-1.0, 0.0)
    rod = math.hypot(right_straight[0] - left_straight[0], right_straight[1] - left_straight[1])
    outer_end = arm_end(1.0, outer_deg)

    def miss(phi: float) -> float:
        end = arm_end(-1.0, phi)
        return math.hypot(end[0] - outer_end[0], end[1] - outer_end[1]) - rod

    lo, hi = -45.0, 45.0
    if miss(lo) * miss(hi) > 0:
        raise ConfigurationError("The Ackermann track rod cannot reach this outer angle with the current arm.")
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if miss(lo) * miss(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)
