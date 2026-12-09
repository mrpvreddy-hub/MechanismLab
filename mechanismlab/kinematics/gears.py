"""Closed-form gear quantities used as configuration checks.

Centre distance, tooth sums and the annular mesh are the assembly checks.
The speed ratios and tooth curves are computed by the gear-train module.
"""

from __future__ import annotations

import math

from mechanismlab.core.exceptions import ValidationError
from mechanismlab.core.formatting import fmt
from mechanismlab.core.solution import WorkedSolution


def _positive(name: str, value: float) -> float:
    if value <= 0:
        raise ValidationError(f"{name} must be positive.")
    return float(value)


def _teeth(name: str, value: float) -> int:
    if abs(value - round(value)) > 1e-6:
        raise ValidationError(f"{name} must be a whole number.")
    teeth = int(round(value))
    if teeth < 1:
        raise ValidationError(f"{name} must be at least 1.")
    return teeth


def spur_centre_distance(module_mm: float, teeth_1: float, teeth_2: float) -> WorkedSolution:
    """External spur centre distance a = m (z1 + z2) / 2."""
    module = _positive("Module", module_mm)
    z1 = _teeth("Input teeth z1", teeth_1)
    z2 = _teeth("Output teeth z2", teeth_2)
    centre = module * (z1 + z2) / 2.0
    return WorkedSolution(
        title="External spur centre distance",
        inputs=[
            ("Module m", f"{fmt(module)} mm"),
            ("Teeth z1", str(z1)),
            ("Teeth z2", str(z2)),
        ],
        equations=[
            "a = m (z1 + z2) / 2",
            "This is the external-mesh centre distance. An internal gear uses a different relation.",
        ],
        substitution=[f"a = {fmt(module)} × ({z1} + {z2}) / 2"],
        intermediate=[f"z1 + z2 = {z1 + z2}", f"m (z1 + z2) = {fmt(module * (z1 + z2))} mm"],
        final_answer=f"Centre distance a = {fmt(centre)} mm.",
        notes=[
            "Interference is reported on the interference topic. "
            "A 20° full-depth pinion needs at least 18 teeth against a rack."
        ],
        ok=True,
    )


def reverted_tooth_sums(z1: float, z2: float, z3: float, z4: float) -> WorkedSolution:
    """Same-module reverted train: the two meshes share a centre distance if the tooth sums match."""
    teeth = [_teeth(f"z{i}", value) for i, value in enumerate((z1, z2, z3, z4), start=1)]
    first = teeth[0] + teeth[1]
    second = teeth[2] + teeth[3]
    matches = first == second
    return WorkedSolution(
        title="Reverted-train centre distances",
        inputs=[(f"z{i}", str(z)) for i, z in enumerate(teeth, start=1)],
        equations=[
            "For one module on both meshes, a1 = a2 when z1 + z2 = z3 + z4.",
            "a = m (z_a + z_b) / 2, so equal sums give equal centre distances.",
        ],
        substitution=[
            f"z1 + z2 = {teeth[0]} + {teeth[1]} = {first}",
            f"z3 + z4 = {teeth[2]} + {teeth[3]} = {second}",
        ],
        intermediate=[f"(z1 + z2) − (z3 + z4) = {first - second}"],
        final_answer=(
            "The two meshes have the same centre distance for a common module."
            if matches
            else "The tooth sums differ, so a common module cannot put both meshes on the same centre distance."
        ),
        notes=["The train value is not evaluated in Phase 1."],
        ok=matches,
    )


def annular_mesh(sun: float, planet: float, ring: float) -> WorkedSolution:
    """Standard planetary mesh on one centre: z_ring = z_sun + 2 z_planet."""
    zs = _teeth("Sun teeth", sun)
    zp = _teeth("Planet teeth", planet)
    zr = _teeth("Ring teeth", ring)
    expected = zs + 2 * zp
    matches = zr == expected
    return WorkedSolution(
        title="Epicyclic annular mesh",
        inputs=[
            ("Sun teeth zs", str(zs)),
            ("Planet teeth zp", str(zp)),
            ("Ring teeth zr", str(zr)),
        ],
        equations=[
            "For equal planets meshing with a sun and an internal ring on one centre, zr = zs + 2 zp.",
        ],
        substitution=[f"zs + 2 zp = {zs} + 2×{zp} = {expected}"],
        intermediate=[f"Specified ring − (zs + 2 zp) = {zr - expected}"],
        final_answer=(
            f"The ring tooth number {zr} satisfies zr = zs + 2 zp."
            if matches
            else f"The ring should have {expected} teeth for this sun and planet, not {zr}."
        ),
        notes=[
            "With the ring fixed, the speed ratio is z_sun / (z_sun − z_ring)."
        ],
        ok=matches,
    )


def cam_angle_sum(
    rise_deg: float, dwell_deg: float, return_deg: float, outer_dwell_deg: float
) -> WorkedSolution:
    """The four cam intervals must cover one revolution."""
    parts = {
        "Rise": rise_deg,
        "Dwell after rise": dwell_deg,
        "Return": return_deg,
        "Outer dwell": outer_dwell_deg,
    }
    for name, value in parts.items():
        if value < -1e-9:
            raise ValidationError(f"{name} angle cannot be negative.")
    total = sum(parts.values())
    ok = abs(total - 360.0) <= 0.2
    return WorkedSolution(
        title="Cam angle closure",
        inputs=[(name, f"{fmt(value)}°") for name, value in parts.items()],
        equations=["Rise + dwell + return + outer dwell = 360°."],
        substitution=[" + ".join(fmt(value) for value in parts.values()) + f" = {fmt(total)}"],
        intermediate=[f"360° − sum = {fmt(360.0 - total)}°"],
        final_answer=(
            "The four intervals close one cam revolution."
            if ok
            else f"The intervals sum to {fmt(total)}°, not 360°."
        ),
        ok=ok,
    )


def prime_circle_radius(follower: str, base_mm: float, roller_mm: float = 0.0) -> WorkedSolution:
    """Prime-circle radius for the three radial followers in the syllabus."""
    base = _positive("Base-circle radius", base_mm)
    follower_key = follower.lower()
    if follower_key == "roller":
        roller = _positive("Roller radius", roller_mm)
        prime = base + roller
        equation = "Prime-circle radius = base-circle radius + roller radius."
        substitution = f"R_prime = {fmt(base)} + {fmt(roller)} = {fmt(prime)} mm"
    elif follower_key in {"knife", "flat"}:
        prime = base
        equation = (
            "For a knife-edge follower, and for the usual flat-faced radial follower, "
            "the prime circle coincides with the base circle."
        )
        substitution = f"R_prime = R_base = {fmt(base)} mm"
        roller = 0.0
    else:
        raise ValidationError(f"Unknown follower type '{follower}'.")
    return WorkedSolution(
        title="Prime circle",
        inputs=[
            ("Follower", follower_key),
            ("Base-circle radius", f"{fmt(base)} mm"),
            ("Roller radius", f"{fmt(roller)} mm" if follower_key == "roller" else "not used"),
        ],
        equations=[equation, "The cam drawing uses this circle as the start of the profile."],
        substitution=[substitution],
        intermediate=[],
        final_answer=f"Prime-circle radius = {fmt(prime)} mm.",
        ok=True,
    )


def full_rotation_slider(crank_mm: float, rod_mm: float) -> WorkedSolution:
    """A slider-crank crank completes a revolution only when r < l."""
    crank = _positive("Crank length", crank_mm)
    rod = _positive("Connecting-rod length", rod_mm)
    ok = crank < rod
    return WorkedSolution(
        title="Slider-crank full-rotation condition",
        inputs=[
            ("Crank r", f"{fmt(crank)} mm"),
            ("Connecting rod l", f"{fmt(rod)} mm"),
        ],
        equations=[
            "For the crank to pass both dead centres, r < l.",
            "Position, velocity and acceleration of the slider are solved in Phase 4.",
        ],
        substitution=[f"l − r = {fmt(rod - crank)} mm"],
        intermediate=[],
        final_answer=(
            "The crank is shorter than the connecting rod and can make a full revolution."
            if ok
            else "The crank is not shorter than the connecting rod, so it cannot pass both dead centres."
        ),
        ok=ok,
    )


def equal_lengths(name: str, first_mm: float, second_mm: float, reason: str) -> WorkedSolution:
    """Report whether two lengths that a mechanism needs to be equal actually are."""
    if first_mm <= 0 or second_mm <= 0:
        raise ValidationError(f"{name} lengths must be positive.")
    difference = abs(first_mm - second_mm)
    ok = difference <= 1e-4
    return WorkedSolution(
        title=name,
        inputs=[
            ("First length", f"{fmt(first_mm)} mm"),
            ("Second length", f"{fmt(second_mm)} mm"),
        ],
        equations=[reason],
        substitution=[f"|first − second| = {fmt(difference, 6)} mm"],
        intermediate=[],
        final_answer="The lengths are equal." if ok else "The lengths are not equal.",
        ok=ok,
    )


def longer_than(name: str, longer_mm: float, shorter_mm: float, reason: str) -> WorkedSolution:
    if longer_mm <= 0 or shorter_mm <= 0:
        raise ValidationError(f"{name} lengths must be positive.")
    ok = longer_mm > shorter_mm
    return WorkedSolution(
        title=name,
        inputs=[
            ("Longer member", f"{fmt(longer_mm)} mm"),
            ("Shorter member", f"{fmt(shorter_mm)} mm"),
        ],
        equations=[reason],
        substitution=[f"Difference = {fmt(longer_mm - shorter_mm)} mm"],
        intermediate=[],
        final_answer="The proportion is satisfied." if ok else "The proportion is not satisfied.",
        ok=ok,
    )


def hooke_layout(alpha1_deg: float, alpha2_deg: float, fork_deg: float) -> WorkedSolution:
    """The standard double-Hooke layout. Speed is not evaluated."""
    for name, value in (
        ("First shaft angle", alpha1_deg),
        ("Second shaft angle", alpha2_deg),
        ("Fork offset", fork_deg),
    ):
        if not math.isfinite(value):
            raise ValidationError(f"{name} must be a finite number.")
    equal_angles = abs(alpha1_deg - alpha2_deg) <= 1e-4
    phased = abs(fork_deg - 90.0) <= 1e-4
    ok = equal_angles and phased
    return WorkedSolution(
        title="Double Hooke's joint layout",
        inputs=[
            ("Shaft angle at the first joint", f"{fmt(alpha1_deg)}°"),
            ("Shaft angle at the second joint", f"{fmt(alpha2_deg)}°"),
            ("Fork phase", f"{fmt(fork_deg)}°"),
        ],
        equations=[
            "A double Hooke's joint cancels the single-joint speed fluctuation when the two shaft angles are equal and the joint forks are phased at 90°.",
            "tan φ = cos α tan θ is the single-joint relation. It is evaluated with the Phase 4 model.",
        ],
        substitution=[
            f"α1 − α2 = {fmt(alpha1_deg - alpha2_deg)}°",
            f"Fork phase − 90° = {fmt(fork_deg - 90.0)}°",
        ],
        intermediate=[],
        final_answer=(
            "The joints are in the standard compensating arrangement."
            if ok
            else "The joints are not in the standard compensating arrangement."
        ),
        notes=["No output speed is reported until the single-joint velocity ratio is tested."],
        ok=ok,
    )
