"""Circle-circle intersection, the kernel of planar link-position analysis.

Two circles of radii r1 and r2 centred at C1 and C2 intersect at the points
derived below. A later four-bar solver calls this twice for the coupler.
SciPy's root finder is checked against the same points in the tests; it is
the numerical fallback for closures that do not reduce to two circles.
"""

from __future__ import annotations

import math

import numpy as np
from scipy import optimize

from mechanismlab.core.exceptions import ConfigurationError, ConvergenceError, ValidationError


def circle_intersections(
    x1: float, y1: float, r1: float, x2: float, y2: float, r2: float
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Return the two intersection points. Tangent circles return the same point twice."""
    if r1 <= 0 or r2 <= 0:
        raise ValidationError("Circle radii must be positive.")
    dx = x2 - x1
    dy = y2 - y1
    distance = math.hypot(dx, dy)
    if distance <= 1e-12 and abs(r1 - r2) <= 1e-9:
        raise ConfigurationError("The two circles coincide, so the intersection is not a pair of points.")
    if distance > r1 + r2 + 1e-8 or distance < abs(r1 - r2) - 1e-8:
        raise ConfigurationError(
            "The circles do not intersect. The links cannot be assembled at this position."
        )
    if distance <= 1e-12:
        raise ConfigurationError("The circle centres coincide but the radii differ.")
    along = (r1 * r1 - r2 * r2 + distance * distance) / (2.0 * distance)
    height_sq = r1 * r1 - along * along
    if height_sq < 0 and height_sq > -1e-8:
        height_sq = 0.0
    if height_sq < 0:
        raise ConfigurationError("The circles do not intersect.")
    height = math.sqrt(height_sq)
    mid_x = x1 + along * dx / distance
    mid_y = y1 + along * dy / distance
    offset_x = -dy * height / distance
    offset_y = dx * height / distance
    return (mid_x + offset_x, mid_y + offset_y), (mid_x - offset_x, mid_y - offset_y)


def solve_nonlinear(residual, guess: np.ndarray) -> np.ndarray:
    """Solve residual(x) = 0 with SciPy. ``residual`` returns a sequence of the same length as ``guess``."""
    guess = np.asarray(guess, dtype=float)
    if guess.ndim != 1 or guess.size == 0:
        raise ValidationError("The initial guess must be a one-dimensional array with at least one value.")
    result = optimize.root(residual, guess, method="hybr")
    if not result.success:
        raise ConvergenceError(result.message or "The nonlinear solver did not converge.")
    return np.asarray(result.x, dtype=float)
