"""Exact straight-line linkages and the pantograph.

Peaucellier: the tracer, the pole and the driven joint stay colinear and
OB · OT = L² − s². When the driven joint's circle passes through the pole,
the tracer's x-coordinate is constant.

Scott Russell: with equal links the tracer stays on the y-axis.

Hart: a six-bar inversor. The crank circle passes through the pole, so the
inverse of the crank pin is a vertical straight line.
"""

from __future__ import annotations

import math

from mechanismlab.core.exceptions import ConfigurationError
from mechanismlab.geometry.circles import circle_intersections


def peaucellier(long: float, side: float, crank: float, fixed: float, theta: float, omega: float) -> dict:
    if min(long, side, crank, fixed) <= 0:
        raise ConfigurationError("Peaucellier lengths must be positive.")
    if long <= side:
        raise ConfigurationError("Each long link must be longer than a rhombus side.")
    bx = fixed + crank * math.cos(theta)
    by = crank * math.sin(theta)
    rb_sq = bx * bx + by * by
    if rb_sq < 1e-8:
        raise ConfigurationError("The driven joint is on the inversion pole. The cell is singular there.")
    k = long * long - side * side
    tx = k * bx / rb_sq
    ty = k * by / rb_sq
    try:
        left, right = circle_intersections(bx, by, side, tx, ty, side)
    except ConfigurationError as exc:
        raise ConfigurationError("The rhombus cannot be assembled at this crank angle.") from exc
    # Velocity of the tracer by differentiating T = k B / |B|².
    # d/dt (B / rb²) = (v rb² − B * 2 B·v) / rb⁴, and v = ω × B for a point, but B is
    # on the crank, so its velocity is ω × (B − C), not ω × B.
    cx, cy = fixed, 0.0
    vx = -omega * (by - cy)
    vy = omega * (bx - cx)
    dot = bx * vx + by * vy
    tx_v = k * (vx * rb_sq - bx * 2.0 * dot) / (rb_sq * rb_sq)
    ty_v = k * (vy * rb_sq - by * 2.0 * dot) / (rb_sq * rb_sq)
    exact = abs(crank - fixed) <= 1e-6
    return {
        "driven": (bx, by),
        "tracer": (tx, ty),
        "side": (left, right),
        "v": (tx_v, ty_v),
        "product": math.hypot(bx, by) * math.hypot(tx, ty),
        "constant": k,
        "exact_line": exact,
        "message": (
            "Peaucellier cell. The tracer and the driven joint are inverse in the pole. "
            + (
                "The crank circle passes through the pole, so the tracer path is an exact straight line."
                if exact
                else "The crank circle does not pass through the pole, so the inverse of that circle is another circle, not a line."
            )
        ),
    }


def scott_russell(link_a: float, link_b: float, theta: float, omega: float) -> dict:
    """Fixed pivot at the origin. ``link_b`` is the radius of the midpoint joint.

    ``link_a`` is the distance from that joint to the slider and to the tracer.
    Equal lengths put the tracer on the y-axis.
    """
    if link_a <= 0 or link_b <= 0:
        raise ConfigurationError("Both Scott Russell links must be positive.")
    bx = link_b * math.cos(theta)
    by = link_b * math.sin(theta)
    gap = link_a * link_a - by * by
    if gap < -1e-8:
        raise ConfigurationError("The slider link cannot reach the x-axis guide at this angle.")
    if gap < 0:
        gap = 0.0
    root = math.sqrt(gap)
    # Two intersections with the guide. Use the one on the same side as cos θ, which
    # is the smooth branch through the equal-link solution x = 2 link cos θ when lengths match.
    slider_x = bx + root if math.cos(theta) >= 0 else bx - root
    # If both are valid, the equal-link identity uses x = 2 L cos θ = bx + L cos θ when link_a = link_b,
    # and bx = L cos θ, root = L |cos θ|, so bx + root when cos≥0 and bx − root when cos<0
    # gives 2 L cos θ. Good.
    px, py = slider_x, 0.0
    # Tracer: B is the midpoint only when the two links are equal. In general the tracer
    # is the point on the line PB such that B is between P and T and BT = link_a? 
    # The bar is the segment from the slider through B, extended by link_a beyond B
    # only when |B−P| = link_a, which is how B was constructed. So T = B + (B − P).
    tx = 2.0 * bx - px
    ty = 2.0 * by - py
    # Velocity of B is ω × r_B.
    bvx = -omega * by
    bvy = omega * bx
    # P = (Bx ± sqrt(link_a² − By²), 0). Differentiate the chosen branch.
    sign = 1.0 if math.cos(theta) >= 0 else -1.0
    if root < 1e-9:
        pvx = bvx
    else:
        # d(root)/dt = (1/(2 root)) * (−2 By vBy) * sign's effect is on the ± 
        d_root = (-by * bvy) / root
        pvx = bvx + sign * d_root
    tvx = 2.0 * bvx - pvx
    tvy = 2.0 * bvy  # py velocity is 0
    return {
        "joint": (bx, by),
        "slider": (px, py),
        "tracer": (tx, ty),
        "v": (tvx, tvy),
        "message": (
            "Scott Russell. Equal moving links put the tracer on the perpendicular through the fixed pivot."
            if abs(link_a - link_b) <= 1e-6
            else "The moving links are unequal, so the tracer leaves the exact straight line."
        ),
    }


def hart(long: float, short: float, theta: float, omega: float) -> dict:
    """Hart's six-bar inversor. The tracer moves on a vertical straight line.

    The long pair has length ``long`` and the short pair has length ``short``.
    The crank is half the long link and is pivoted so that its circle passes
    through the pole. The crank pin and the tracer are inverse points in that
    pole, with product (long² − short²) / 4. The inverse of a circle through
    the pole is the line x = (long² − short²) / (4 long).
    """
    if long <= short or short <= 0:
        raise ConfigurationError("Hart's cell needs the long pair longer than the short pair.")
    crank = long / 2.0
    constant = (long * long - short * short) / 4.0
    pin_x = crank + crank * math.cos(theta)
    pin_y = crank * math.sin(theta)
    radius_sq = pin_x * pin_x + pin_y * pin_y
    if radius_sq < 1.0:
        raise ConfigurationError("The crank pin is on the pole. Hart's inversor is singular there.")
    tracer_x = constant * pin_x / radius_sq
    tracer_y = constant * pin_y / radius_sq
    try:
        first, second = circle_intersections(0.0, 0.0, short / 2.0, pin_x, pin_y, long / 2.0)
    except ConfigurationError as exc:
        raise ConfigurationError(
            "Hart's cell does not assemble at this crank angle. Move the crank toward a right angle with the pole."
        ) from exc

    def cross(point: tuple[float, float]) -> float:
        return point[0] * pin_y - point[1] * pin_x

    joint_a = first if cross(first) >= cross(second) else second
    joint_d = (-joint_a[0], -joint_a[1])
    joint_b = (2.0 * pin_x - joint_a[0], 2.0 * pin_y - joint_a[1])
    joint_c = (2.0 * tracer_x - joint_d[0], 2.0 * tracer_y - joint_d[1])
    line_x = constant / long
    half = 0.5 * theta
    cosine = math.cos(half)
    tracer_vy = 0.0 if abs(cosine) < 1e-8 else line_x * omega / (2.0 * cosine * cosine)
    return {
        "A": joint_a,
        "B": joint_b,
        "C": joint_c,
        "D": joint_d,
        "pivot": (crank, 0.0),
        "pin": (pin_x, pin_y),
        "tracer": (tracer_x, tracer_y),
        "pole": (0.0, 0.0),
        "v": (0.0, tracer_vy),
        "line_x": line_x,
        "message": (
            "Hart's inversor. The crank circle passes through the pole, so the inverse of the crank pin "
            f"travels on the straight line x = {line_x:.2f} mm."
        ),
    }


def pantograph(input_length: float, output_length: float, theta: float, omega: float) -> dict:
    """One prescribed path for the two-freedom pantograph: a scaled oval.

    The linkage keeps the fixed pivot, the input point and the output point
    colinear. The scale is the ratio of the arm lengths.
    """
    if input_length <= 0 or output_length <= 0:
        raise ConfigurationError("Pantograph arms must be positive.")
    scale = output_length / input_length
    # Stay inside the input arm. The radial motion is part of the prescribed path.
    radius = input_length * (0.55 + 0.3 * math.sin(theta))
    ix = radius * math.cos(theta)
    iy = radius * 0.65 * math.sin(theta)
    ox = scale * ix
    oy = scale * iy
    dr = input_length * 0.3 * math.cos(theta) * omega
    ivx = dr * math.cos(theta) + radius * (-math.sin(theta)) * omega
    ivy = 0.65 * (dr * math.sin(theta) + radius * math.cos(theta) * omega)
    return {
        "input": (ix, iy),
        "output": (ox, oy),
        "scale": scale,
        "v": (scale * ivx, scale * ivy),
        "message": f"Pantograph scale k = {output_length:.4g} / {input_length:.4g}. The output vector is k times the input vector.",
    }
