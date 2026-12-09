"""Planar Gruebler / Kutzbach mobility and the spatial Kutzbach count.

SymPy holds the symbolic expression. Substitution uses the same expression
so the displayed algebra and the returned integer cannot drift apart.
"""

from __future__ import annotations

import sympy as sp

from mechanismlab.core.exceptions import ValidationError
from mechanismlab.core.formatting import fmt
from mechanismlab.core.solution import WorkedSolution

_N, _J1, _J2 = sp.symbols("n j_1 j_2", integer=True, nonnegative=True)
PLANAR_EXPRESSION = sp.Integer(3) * (_N - 1) - 2 * _J1 - _J2

_NS, _S1, _S2, _S3, _S4, _S5 = sp.symbols(
    "n j_1 j_2 j_3 j_4 j_5", integer=True, nonnegative=True
)
SPATIAL_EXPRESSION = (
    sp.Integer(6) * (_NS - 1) - 5 * _S1 - 4 * _S2 - 3 * _S3 - 2 * _S4 - _S5
)


def _whole(name: str, value: float, minimum: int = 0) -> int:
    if abs(value - round(value)) > 1e-6:
        raise ValidationError(f"{name} must be a whole number.")
    number = int(round(value))
    if number < minimum:
        raise ValidationError(f"{name} must be at least {minimum}.")
    return number


def planar_mobility(n: float, j1: float, j2: float = 0) -> WorkedSolution:
    """Mobility of a planar linkage.

    Gruebler's criterion is the lower-pair form, j2 = 0.
    Kutzbach's planar criterion is F = 3(n - 1) - 2 j1 - j2.
    n includes the fixed link. j1 counts 1-DOF joints (revolute, prismatic).
    j2 counts 2-DOF joints (higher pairs such as a cam or gear contact).
    """
    links = _whole("Number of links n", n, minimum=1)
    lower = _whole("Number of lower pairs j1", j1)
    higher = _whole("Number of higher pairs j2", j2)
    substituted = PLANAR_EXPRESSION.subs({_N: links, _J1: lower, _J2: higher})
    mobility = int(substituted)
    three_n = 3 * (links - 1)
    lower_term = 2 * lower
    if mobility < 0:
        meaning = "a statically indeterminate or over-constrained structure"
    elif mobility == 0:
        meaning = "a locked structure (a truss), not a mechanism"
    elif mobility == 1:
        meaning = "a constrained mechanism with one input"
    else:
        meaning = f"a mechanism that needs {mobility} independent inputs"
    return WorkedSolution(
        title="Planar mobility (Gruebler / Kutzbach)",
        inputs=[
            ("Number of links n, including the frame", str(links)),
            ("Lower pairs j1 (1 DOF: revolute or prismatic)", str(lower)),
            ("Higher pairs j2 (2 DOF)", str(higher)),
        ],
        equations=[
            "F = 3(n − 1) − 2 j1 − j2",
            f"Symbolic form: {PLANAR_EXPRESSION}",
            "Gruebler's criterion is this expression with j2 = 0.",
        ],
        substitution=[
            f"F = 3({links} − 1) − 2({lower}) − {higher}",
        ],
        intermediate=[
            f"3(n − 1) = {three_n}",
            f"2 j1 = {lower_term}",
            f"F = {three_n} − {lower_term} − {higher} = {mobility}",
        ],
        final_answer=f"F = {mobility}. The assembly is {meaning}.",
        notes=[
            "A binary link has two elements. Count each 1-DOF joint once.",
            "If two links meet at a pin with a third link, count two revolute joints.",
        ],
        ok=True,
    )


def spatial_mobility(
    n: float,
    j1: float,
    j2: float = 0,
    j3: float = 0,
    j4: float = 0,
    j5: float = 0,
) -> WorkedSolution:
    """Spatial Kutzbach criterion.

    ji is the number of joints that have i degrees of freedom.
    A revolute or prismatic joint is j1. A cylindrical joint is j2.
    A spherical joint is j3.
    """
    links = _whole("Number of links n", n, minimum=1)
    counts = [
        _whole("1-DOF joints j1", j1),
        _whole("2-DOF joints j2", j2),
        _whole("3-DOF joints j3", j3),
        _whole("4-DOF joints j4", j4),
        _whole("5-DOF joints j5", j5),
    ]
    symbols = (_S1, _S2, _S3, _S4, _S5)
    substituted = SPATIAL_EXPRESSION.subs({_NS: links, **dict(zip(symbols, counts))})
    mobility = int(substituted)
    free = 6 * (links - 1)
    removed = 5 * counts[0] + 4 * counts[1] + 3 * counts[2] + 2 * counts[3] + counts[4]
    return WorkedSolution(
        title="Spatial mobility (Kutzbach)",
        inputs=[
            ("Number of links n, including the frame", str(links)),
            ("j1, j2, j3, j4, j5", ", ".join(str(value) for value in counts)),
        ],
        equations=[
            "F = 6(n − 1) − 5 j1 − 4 j2 − 3 j3 − 2 j4 − j5",
            f"Symbolic form: {SPATIAL_EXPRESSION}",
        ],
        substitution=[
            "F = 6({n} − 1) − 5({j1}) − 4({j2}) − 3({j3}) − 2({j4}) − {j5}".format(
                n=links,
                j1=counts[0],
                j2=counts[1],
                j3=counts[2],
                j4=counts[3],
                j5=counts[4],
            )
        ],
        intermediate=[
            f"6(n − 1) = {free}",
            f"Constraints removed = {removed}",
            f"F = {free} − {removed} = {mobility}",
        ],
        final_answer=f"F = {mobility}.",
        notes=["A revolute joint in space is a 1-DOF joint and removes 5 freedoms."],
        ok=True,
    )
