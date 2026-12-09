"""Thirteen-section learning record for every syllabus topic."""

from __future__ import annotations

def _validated_codes() -> frozenset[str]:
    from mechanismlab.models.registry import VALIDATED

    return VALIDATED


TAILS = {
    "four_bar": "The figure is the vector-loop solution: position, angular velocity, angular acceleration and transmission angle.",
    "watt_line": "The side links are checked for equality. The tracer is the coupler midpoint and its path is drawn from the same loop.",
    "tchebicheff": "The Grashof class is reported. The tracer is the coupler midpoint.",
    "roberts": "The tracer completes an equilateral triangle on the coupler. The path comes from the vector loop.",
    "grasshopper": "The tracer is a point on the coupler extended past the output joint.",
    "slider_family": "Where this topic is a slider-crank, displacement, velocity and acceleration use s = r cos θ + l cos φ with sin φ = (r/l) sin θ.",
    "slotted_qrm": "The lever angle is the line from the lever pivot through the crank pin. Stroke angles use cos(θ_return / 2) = r / d.",
    "whitworth": "The driving crank encloses the second centre. Ram motion is the connecting-rod closure, not the slotted-lever formula.",
    "peaucellier": "The tracer is the inverse of the driven joint in the pole: OB · OT = L² − s².",
    "hart": "The crank circle passes through the pole. The tracer is the inverse of the crank pin and stays on a vertical line.",
    "scott_russell": "Equal moving links put the tracer on the perpendicular through the fixed pivot.",
    "pantograph": "The output point is the input point multiplied by the arm ratio.",
    "hooke_double": "Equal shaft angles and a 90° fork make the output angle follow the input angle, so the speed ratio is 1.",
    "cam_terms": "The figure is a radial cam using simple-harmonic motion. The results are s, v and a of that law.",
    "cam_type": "A radial or cylindrical cam uses the simple-harmonic law. A wedge uses s = (lift / stroke) × x.",
    "follower_motion": "The displacement diagram and the follower are the selected law over one cam cycle.",
    "cam_roller": "The profile is the pitch curve offset inward by the roller radius. An undercut profile is refused.",
    "cam_knife": "The profile radius at cam angle θ is the base radius plus s(θ).",
    "cam_flat": "The profile is the envelope of the flat face. The contact offset is ds/dθ.",
    "follower_roller": "The prime circle is the base circle plus the roller radius. The profile is offset by that radius.",
    "follower_knife": "The pitch curve and the profile coincide. The radius is the base radius plus s(θ).",
    "follower_flat": "The contact point moves across the face by ds/dθ. The face width covers the largest offset.",
    "friction": "External rolling uses ω2/ω1 = −d1/d2 and centre distance (d1 + d2)/2.",
    "helical": "The centre distance uses the normal module: a = m_n (z1 + z2) / (2 cos β).",
    "bevel": "The pinion pitch angle satisfies tan γ = sin Σ / (z2/z1 + cos Σ). At 90° this is tan γ = z1/z2.",
    "worm": "The speed ratio is the number of starts divided by the wheel teeth. The lead is starts × π × axial module.",
    "spur": "External centre distance is m(z1 + z2)/2. The drawn flank is an involute of the base circle.",
    "simple_train": "One external mesh gives the train value −z1/z2.",
    "gear_study": "The pitch circles, the line of action and the tooth curve are drawn from the same module and pressure angle.",
    "compound": "The train value is (z1/z2) × (z3/z4). Two external meshes make that value positive.",
    "reverted_train": "The train is drawn only when z1 + z2 = z3 + z4. The train value is the compound product.",
    "epicyclic": "With the ring fixed, ω_carrier / ω_sun = z_sun / (z_sun − z_ring).",
    "default": "Output coordinates are not calculated in this phase. The view shows the prescribed input angle.",
}


def learning(
    code: str,
    category: str,
    introduction: str,
    objective: str,
    construction: str,
    principle: str,
    links: str,
    dof: str,
    equations: str,
    applications: str,
    advantages: str,
    limitations: str,
    observations: str,
) -> dict[str, str]:
    from mechanismlab.education.lecture_examples import lecture_note

    tail = TAILS.get(category, TAILS["default"])
    example = lecture_note(code)
    if example is None:
        example = (
            "Worked numbers for this topic are the values in the Results panel. "
            "An automated test checks the same equations against a known case or a finite difference."
        )
    return {
        "introduction": introduction,
        "objective": objective,
        "construction": construction,
        "working_principle": principle,
        "links_and_joints": links,
        "degree_of_freedom": dof,
        "governing_equations": f"{equations} {tail}",
        "applications": applications,
        "advantages": advantages,
        "limitations": limitations,
        "engineering_observations": observations,
        "numerical_example": example,
        "practical_experiment": (
            "The experiment record is listed under Virtual Experiments. "
            "The guided observation table, graphs and viva questions are added with the mechanism model."
        ),
    }


def topic(
    *,
    unit: str,
    code: str,
    module: str,
    name: str,
    syllabus_name: str,
    category: str,
    summary: str,
    phase: int,
    dof: int | None,
    outcomes: str,
    params: list[dict],
    introduction: str,
    objective: str,
    construction: str,
    principle: str,
    links: str,
    dof_text: str,
    equations: str,
    applications: str,
    advantages: str,
    limitations: str,
    observations: str,
) -> dict:
    return {
        "unit": unit,
        "code": code,
        "module": module,
        "name": name,
        "syllabus_name": syllabus_name,
        "category": category,
        "summary": summary,
        "status": "validated" if code in _validated_codes() else "not_started",
        "phase": phase,
        "dof": dof,
        "outcomes": outcomes,
        "params": params,
        "learning": learning(
            code,
            category,
            introduction,
            objective,
            construction,
            principle,
            links,
            dof_text,
            equations,
            applications,
            advantages,
            limitations,
            observations,
        ),
    }
