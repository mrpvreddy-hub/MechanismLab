"""Four-bar assembly and Grashof classification from the four link lengths."""

from __future__ import annotations

from mechanismlab.core.exceptions import ValidationError
from mechanismlab.core.formatting import fmt
from mechanismlab.core.solution import WorkedSolution

_TOL_MM = 1e-4

_EXPLANATION = {
    "cannot-assemble": (
        "The longest link is not shorter than the sum of the other three, "
        "so the chain cannot close."
    ),
    "degenerate": (
        "The longest link equals the sum of the other three. "
        "The chain can only lie flat and is not a movable four-bar."
    ),
    "parallelogram": (
        "Opposite links are equal, so this is a parallelogram (change-point) linkage. "
        "Both side links can revolve, as in a locomotive coupling rod. "
        "At the folded positions the motion is not uniquely determined."
    ),
    "crank-rocker": (
        "Grashof crank-rocker. The shortest link is the crank and can revolve fully. "
        "The output link oscillates."
    ),
    "rocker-crank": (
        "Grashof rocker-crank. The shortest link is the output, so that link can "
        "revolve fully. If the other side link is used as the driver, it rocks."
    ),
    "double-crank": (
        "Grashof double crank (drag link). The shortest link is the frame, "
        "so both side links can revolve fully."
    ),
    "grashof-double-rocker": (
        "Grashof double rocker. The shortest link is the coupler. "
        "Both side links rock, while the coupler can revolve relative to its neighbours."
    ),
    "triple-rocker": (
        "Non-Grashof triple rocker. No link can make a full revolution relative to another."
    ),
    "change-point": (
        "Change-point linkage: s + l = p + q. The links can become colinear, "
        "and at that position the assembly does not determine a unique next motion."
    ),
}


def _positive(name: str, value: float) -> float:
    if value <= 0:
        raise ValidationError(f"The {name} length must be positive.")
    return float(value)


def classify_four_bar(
    crank_mm: float,
    coupler_mm: float,
    output_mm: float,
    fixed_mm: float,
) -> WorkedSolution:
    """Classify a four-bar from link lengths, in millimetres.

    Link names follow the usual convention: crank and output are the side
    links, the coupler is opposite the fixed link.
    """
    lengths = {
        "crank": _positive("crank", crank_mm),
        "coupler": _positive("coupler", coupler_mm),
        "output": _positive("output", output_mm),
        "fixed": _positive("fixed", fixed_mm),
    }
    ordered = sorted(lengths.values())
    longest = ordered[-1]
    others = ordered[0] + ordered[1] + ordered[2]
    inputs = [(f"{name} (mm)", fmt(value)) for name, value in lengths.items()]
    equations = [
        "Assembly: longest link < sum of the other three.",
        "Grashof test: s + l ? p + q, where s is the shortest link and l the longest.",
        "Opposite links are the crank with the output, and the coupler with the frame.",
    ]

    def _base(final: str, steps: list[str], kind: str, ok: bool) -> WorkedSolution:
        return WorkedSolution(
            title="Four-bar assembly and Grashof class",
            inputs=inputs,
            equations=equations,
            substitution=[
                f"Lengths in ascending order: {', '.join(fmt(v) for v in ordered)} mm",
                f"Longest = {fmt(longest)} mm",
                f"Sum of the other three = {fmt(others)} mm",
            ],
            intermediate=steps,
            final_answer=final,
            notes=[_EXPLANATION[kind]],
            ok=ok,
        )

    if longest > others + _TOL_MM:
        return _base(
            "The four links cannot form a closed chain.",
            [f"{fmt(longest)} > {fmt(others)}, so the loop cannot close."],
            "cannot-assemble",
            False,
        )
    if abs(longest - others) <= _TOL_MM:
        return _base(
            "Degenerate chain: the links can only lie on a straight line.",
            [f"{fmt(longest)} = {fmt(others)}."],
            "degenerate",
            False,
        )

    crank, coupler, output, fixed = (
        lengths["crank"],
        lengths["coupler"],
        lengths["output"],
        lengths["fixed"],
    )
    if abs(crank - output) <= _TOL_MM and abs(coupler - fixed) <= _TOL_MM:
        return _base(
            "Parallelogram linkage (change-point double crank).",
            [
                f"Crank = output = {fmt(crank)} mm",
                f"Coupler = fixed = {fmt(coupler)} mm",
            ],
            "parallelogram",
            True,
        )

    shortest_length = ordered[0]
    longest_length = ordered[-1]
    shortest_names = [
        name for name, value in lengths.items() if abs(value - shortest_length) <= _TOL_MM
    ]
    longest_names = [
        name for name, value in lengths.items() if abs(value - longest_length) <= _TOL_MM
    ]
    sum_extreme = shortest_length + longest_length
    sum_other = sum(lengths.values()) - sum_extreme
    comparison = sum_extreme - sum_other
    steps = [
        f"s = {fmt(shortest_length)} mm ({', '.join(shortest_names)})",
        f"l = {fmt(longest_length)} mm ({', '.join(longest_names)})",
        f"s + l = {fmt(sum_extreme)} mm",
        f"p + q = {fmt(sum_other)} mm",
    ]
    if abs(comparison) <= _TOL_MM:
        kind = "change-point"
        final = "Change-point four-bar (s + l = p + q)."
    elif comparison < 0:
        steps.append(f"s + l < p + q by {fmt(sum_other - sum_extreme)} mm, so the chain is Grashof.")
        if len(shortest_names) != 1:
            kind = "change-point"
            final = "Grashof test is strict, but the shortest length is shared. Treat it as a special case."
        else:
            kind = {
                "crank": "crank-rocker",
                "output": "rocker-crank",
                "fixed": "double-crank",
                "coupler": "grashof-double-rocker",
            }[shortest_names[0]]
            final = _EXPLANATION[kind].split(".")[0] + "."
    else:
        steps.append(f"s + l > p + q by {fmt(comparison)} mm, so the chain is non-Grashof.")
        kind = "triple-rocker"
        final = "Triple rocker (non-Grashof)."
    return _base(final, steps, kind, True)
