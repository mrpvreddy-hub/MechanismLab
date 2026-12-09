"""Category checks shown in the results panel before a linkage model exists."""

from __future__ import annotations

from mechanismlab.core.exceptions import ValidationError
from mechanismlab.core.formatting import fmt
from mechanismlab.core.solution import WorkedSolution
from mechanismlab.kinematics.gears import (
    annular_mesh,
    cam_angle_sum,
    equal_lengths,
    full_rotation_slider,
    hooke_layout,
    longer_than,
    prime_circle_radius,
    reverted_tooth_sums,
    spur_centre_distance,
)
from mechanismlab.kinematics.grashof import classify_four_bar
from mechanismlab.kinematics.quick_return import (
    slot_reaches_pin,
    slotted_lever_timing,
    whitworth_proportion,
)

_FOUR_BAR = {"four_bar", "watt_line", "tchebicheff", "roberts", "grasshopper"}
_SLIDER = {"slider_family"}


def derived_solutions(category: str, params: dict[str, float]) -> list[WorkedSolution]:
    """Return every foundation check that applies to this topic. Never raises on a bad proportion."""
    solutions: list[WorkedSolution] = []
    if category in _FOUR_BAR:
        solutions.append(
            classify_four_bar(
                params["crank_mm"],
                params["coupler_mm"],
                params["output_mm"],
                params["fixed_mm"],
            )
        )
    if category == "watt_line":
        solutions.append(
            equal_lengths(
                "Watt side-link proportion",
                params["crank_mm"],
                params["output_mm"],
                "In the classical Watt linkage the side links are equal and the tracing point is the coupler midpoint.",
            )
        )
    if category in _SLIDER:
        solutions.append(full_rotation_slider(params["crank_mm"], params["rod_mm"]))
    if category == "slotted_qrm":
        solutions.append(slotted_lever_timing(params["crank_mm"], params["centre_mm"]))
        solutions.append(
            slot_reaches_pin(params["lever_mm"], params["crank_mm"], params["centre_mm"])
        )
    if category == "whitworth":
        solutions.append(whitworth_proportion(params["crank_mm"], params["centre_mm"]))
    if category == "peaucellier":
        solutions.append(
            longer_than(
                "Peaucellier cell",
                params["long_mm"],
                params["rhombus_mm"],
                "The two equal long links must be longer than a side of the rhombus so the cell can be assembled.",
            )
        )
    if category == "hart":
        solutions.append(
            longer_than(
                "Hart inversor proportion",
                params["long_mm"],
                params["short_mm"],
                "Hart's inversor uses a crossed parallelogram. The longer pair must exceed the shorter pair.",
            )
        )
    if category == "scott_russell":
        solutions.append(
            equal_lengths(
                "Scott Russell equal-link condition",
                params["link_a_mm"],
                params["link_b_mm"],
                "Scott Russell's linkage traces an exact straight line when the two moving links are equal.",
            )
        )
    if category == "hooke_double":
        solutions.append(
            hooke_layout(params["alpha1_deg"], params["alpha2_deg"], params["fork_deg"])
        )
    if {"rise_deg", "dwell_deg", "return_deg", "outer_dwell_deg"} <= params.keys():
        solutions.append(
            cam_angle_sum(
                params["rise_deg"],
                params["dwell_deg"],
                params["return_deg"],
                params["outer_dwell_deg"],
            )
        )
    if category == "cam_roller":
        solutions.append(
            prime_circle_radius("roller", params["base_mm"], params["roller_mm"])
        )
    if category in {"cam_knife", "cam_flat", "follower_knife", "follower_flat"}:
        follower = "flat" if "flat" in category else "knife"
        solutions.append(prime_circle_radius(follower, params["base_mm"]))
    if category == "follower_roller":
        solutions.append(prime_circle_radius("roller", params["base_mm"], params["roller_mm"]))
    if category in {"spur", "simple_train", "gear_study"}:
        solutions.append(
            spur_centre_distance(params["module_mm"], params["z1"], params["z2"])
        )
    if category == "reverted_train":
        solutions.append(
            reverted_tooth_sums(params["z1"], params["z2"], params["z3"], params["z4"])
        )
    if category == "epicyclic":
        solutions.append(
            annular_mesh(params["sun_teeth"], params["planet_teeth"], params["ring_teeth"])
        )
    if category == "pantograph":
        solutions.append(_pantograph_scale(params["scale_factor"], params["input_mm"], params["output_mm"]))
    return solutions


def _pantograph_scale(scale: float, input_mm: float, output_mm: float) -> WorkedSolution:
    if input_mm <= 0 or output_mm <= 0:
        raise ValidationError("Pantograph arm lengths must be positive.")
    if scale <= 0:
        raise ValidationError("The scale factor must be positive.")
    ratio = output_mm / input_mm
    ok = abs(ratio - scale) <= 1e-3
    return WorkedSolution(
        title="Pantograph scale",
        inputs=[
            ("Scale factor k", fmt(scale)),
            ("Input arm", f"{fmt(input_mm)} mm"),
            ("Output arm", f"{fmt(output_mm)} mm"),
        ],
        equations=[
            "For the colinear pantograph used here, k = (output arm) / (input arm).",
            "k > 1 enlarges the copied path and k < 1 reduces it.",
        ],
        substitution=[f"output / input = {fmt(output_mm)} / {fmt(input_mm)} = {fmt(ratio, 4)}"],
        intermediate=[f"k − (output / input) = {fmt(scale - ratio, 4)}"],
        final_answer=(
            f"The arm lengths agree with a scale of {fmt(scale)}."
            if ok
            else f"The arm ratio is {fmt(ratio, 4)}, which does not match the scale factor {fmt(scale)}."
        ),
        notes=["The copied trajectory is drawn with the Phase 3 pantograph model."],
        ok=ok,
    )
