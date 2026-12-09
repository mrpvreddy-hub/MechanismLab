"""Stroke angles of the crank and slotted-lever quick-return mechanism.

Geometry used
-------------
O is the crank centre and C is the lever pivot. OC = d and the crank radius is r,
with r < d. The lever centre-line always passes through C and the crank pin.
Its extreme directions are the tangents from C to the crank circle.

In the right triangle formed by O, C and a tangent point T (right-angled at T):

    cos(angle TOC) = r / d

The crank rotation between the two extreme positions, on the side facing C, is

    theta_return = 2 arccos(r / d)

This is the shorter angle (it is at most 180°). The forward stroke occupies the
remaining rotation. With constant crank speed the time ratio is

    (2 pi - theta_return) / theta_return
"""

from __future__ import annotations

import math

from mechanismlab.core.exceptions import ValidationError
from mechanismlab.core.formatting import fmt
from mechanismlab.core.solution import WorkedSolution


def slotted_lever_timing(crank_mm: float, centre_mm: float) -> WorkedSolution:
    """Return stroke, forward stroke and time ratio for a crank and slotted lever."""
    if crank_mm <= 0 or centre_mm <= 0:
        raise ValidationError("Crank length and centre distance must be positive.")
    if crank_mm >= centre_mm:
        return WorkedSolution(
            title="Crank and slotted-lever time ratio",
            inputs=[
                ("Crank length r", f"{fmt(crank_mm)} mm"),
                ("Distance between fixed centres d", f"{fmt(centre_mm)} mm"),
            ],
            equations=["cos(θ_return / 2) = r / d, which requires r < d."],
            substitution=[f"r / d = {fmt(crank_mm / centre_mm)}"],
            intermediate=[],
            final_answer=(
                "These lengths are not a crank and slotted lever. "
                "The crank must be shorter than the distance between the fixed centres. "
                "If the crank is longer, the arrangement is the Whitworth type."
            ),
            ok=False,
        )

    ratio = crank_mm / centre_mm
    half_rad = math.acos(ratio)
    return_rad = 2.0 * half_rad
    forward_rad = 2.0 * math.pi - return_rad
    time_ratio = forward_rad / return_rad
    return_deg = math.degrees(return_rad)
    forward_deg = math.degrees(forward_rad)
    half_deg = math.degrees(half_rad)
    return WorkedSolution(
        title="Crank and slotted-lever time ratio",
        inputs=[
            ("Crank length r", f"{fmt(crank_mm)} mm"),
            ("Distance between fixed centres d", f"{fmt(centre_mm)} mm"),
        ],
        equations=[
            "Extreme lever positions are the tangents from the lever pivot to the crank circle.",
            "cos(θ_return / 2) = r / d",
            "θ_forward = 360° − θ_return",
            "Time ratio = θ_forward / θ_return, at constant crank speed.",
        ],
        substitution=[
            f"r / d = {fmt(crank_mm)} / {fmt(centre_mm)} = {fmt(ratio, 6)}",
            f"θ_return / 2 = arccos({fmt(ratio, 6)}) = {fmt(half_deg)}°",
        ],
        intermediate=[
            f"θ_return = {fmt(return_deg)}°",
            f"θ_forward = {fmt(forward_deg)}°",
            f"θ_forward + θ_return = {fmt(forward_deg + return_deg)}°",
        ],
        final_answer=(
            f"Time of cutting / time of return = {fmt(time_ratio, 4)}. "
            f"Return occupies {fmt(return_deg)}° of crank rotation and "
            f"the forward stroke occupies {fmt(forward_deg)}°."
        ),
        notes=[
            "The lever length is not required for the time ratio. "
            "It must still be long enough to reach the far crank-pin position.",
        ],
        ok=True,
    )


def whitworth_proportion(crank_mm: float, centre_mm: float) -> WorkedSolution:
    """Check the Whitworth proportion. The time-ratio formula is not reused here."""
    if crank_mm <= 0 or centre_mm <= 0:
        raise ValidationError("Crank length and centre distance must be positive.")
    enclosed = crank_mm > centre_mm
    return WorkedSolution(
        title="Whitworth proportion",
        inputs=[
            ("Driving crank length r", f"{fmt(crank_mm)} mm"),
            ("Distance between fixed centres d", f"{fmt(centre_mm)} mm"),
        ],
        equations=[
            "Whitworth quick return: the driving-crank circle encloses the second fixed centre, so r > d.",
            "The slotted-lever formula cos(θ/2) = r/d does not apply when r > d.",
        ],
        substitution=[f"r − d = {fmt(crank_mm - centre_mm)} mm"],
        intermediate=[],
        final_answer=(
            "The crank circle encloses the second fixed centre, which is the Whitworth proportion."
            if enclosed
            else "The crank does not enclose the second fixed centre. This proportion is the slotted-lever type, not Whitworth."
        ),
        notes=[
            "The Whitworth stroke angle and time ratio are calculated with the Phase 2 model, "
            "after the output crank and connecting rod are solved together."
        ],
        ok=enclosed,
    )


def slot_reaches_pin(lever_mm: float, crank_mm: float, centre_mm: float) -> WorkedSolution:
    """The slotted lever, measured from its pivot, must reach the far pin position."""
    if min(lever_mm, crank_mm, centre_mm) <= 0:
        raise ValidationError("Lever, crank and centre distance must be positive.")
    required = centre_mm + crank_mm
    reaches = lever_mm + 1e-6 >= required
    return WorkedSolution(
        title="Slotted-lever reach",
        inputs=[
            ("Lever length from its pivot", f"{fmt(lever_mm)} mm"),
            ("Crank length r", f"{fmt(crank_mm)} mm"),
            ("Centre distance d", f"{fmt(centre_mm)} mm"),
        ],
        equations=[
            "Distance from the lever pivot to the crank pin ranges from |d − r| to d + r.",
            "A lever measured from the pivot must satisfy L ≥ d + r.",
        ],
        substitution=[f"d + r = {fmt(centre_mm)} + {fmt(crank_mm)} = {fmt(required)} mm"],
        intermediate=[f"L − (d + r) = {fmt(lever_mm - required)} mm"],
        final_answer=(
            f"The lever reaches the far pin position ({fmt(required)} mm)."
            if reaches
            else f"The lever is shorter than d + r = {fmt(required)} mm, so the pin leaves the slot in this teaching model."
        ),
        ok=reaches,
    )
