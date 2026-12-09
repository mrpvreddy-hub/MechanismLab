"""Keep a crank inside the angles where a linkage can be assembled.

Hart's inversor and Peaucellier's cell both drive a joint around a circle
that passes through a pole. The cell comes apart at that pole. Playback
therefore rocks the crank through one working arc instead of turning a
full circle and replacing the figure with an error.
"""

from __future__ import annotations

import math

from mechanismlab.core.exceptions import ConfigurationError


def assembly_arcs(probe) -> tuple[tuple[float, float], ...]:
    """Closed working intervals, in radians. A wrapped interval may end past 2π."""
    flags = []
    for degree in range(360):
        try:
            probe(math.radians(degree))
            flags.append(True)
        except ConfigurationError:
            flags.append(False)
    runs: list[list[int]] = []
    index = 0
    while index < 360:
        if not flags[index]:
            index += 1
            continue
        end = index
        while end < 360 and flags[end]:
            end += 1
        runs.append([index, end])
        index = end
    if len(runs) >= 2 and runs[0][0] == 0 and runs[-1][1] == 360:
        last = runs.pop()
        first = runs.pop(0)
        runs.append([last[0], first[1] + 360])
    arcs = []
    for start, end in runs:
        if end - start >= 2:
            arcs.append((math.radians(start), math.radians(end - 1)))
    return tuple(arcs)


def _representative(theta: float, lo: float, hi: float) -> tuple[float, bool]:
    """Angle equivalent to ``theta`` shifted into the arc, and whether it landed inside."""
    raw = lo + (theta - lo) % (2.0 * math.pi)
    if lo - 1e-9 <= raw <= hi + 1e-9:
        return raw, True
    if (raw - hi) <= (lo + 2.0 * math.pi - raw):
        return hi, False
    return lo, False


def _gap(theta: float, lo: float, hi: float) -> float:
    raw = lo + (theta - lo) % (2.0 * math.pi)
    if lo <= raw <= hi:
        return 0.0
    return min(raw - hi, lo + 2.0 * math.pi - raw)


def choose_arc(theta0: float, arcs: tuple[tuple[float, float], ...]) -> tuple[float, float]:
    return min(arcs, key=lambda arc: _gap(theta0, arc[0], arc[1]))


def rocking_crank(
    theta: float,
    omega: float,
    theta0: float,
    arcs: tuple[tuple[float, float], ...],
) -> tuple[float, float, str]:
    """Return the crank angle, its angular velocity, and a short explanation.

    ``theta`` and ``omega`` are the prescribed playback motion. The returned
    angle stays inside one working arc and reverses smoothly at each end.
    """
    if not arcs:
        raise ConfigurationError("This linkage does not assemble at any crank angle.")
    lo, hi = choose_arc(theta0, arcs)
    if hi - lo >= math.radians(350):
        return theta, omega, ""
    margin = min(math.radians(3.0), 0.12 * (hi - lo))
    lo2, hi2 = lo + margin, hi - margin
    span = hi2 - lo2
    if span <= math.radians(4):
        raise ConfigurationError("The working range of this crank is too small to animate.")
    start, _inside = _representative(theta0, lo2, hi2)
    start = min(hi2, max(lo2, start))
    travel = 2.0 * span
    phase = (start - lo2 + (theta - theta0)) % travel
    if phase < span:
        angle = lo2 + phase
        direction = 1.0
    else:
        angle = hi2 - (phase - span)
        direction = -1.0
    low = math.degrees(lo2) % 360.0
    high = math.degrees(hi2) % 360.0
    note = (
        f"The crank rocks between {low:.0f}° and {high:.0f}°. "
        "A full turn would pull this linkage apart."
    )
    return angle, direction * omega, note
