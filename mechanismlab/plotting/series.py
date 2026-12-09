"""Sample a model, or the prescribed input, over one interval.

Sampling is independent of the animation timer. The graph uses this module.
The timer only asks the model for the instant currently on screen.
"""

from __future__ import annotations

import math
from typing import Callable

import numpy as np

from mechanismlab.core.exceptions import ValidationError
from mechanismlab.core.formatting import wrap_degrees
from mechanismlab.kinematics.frames import FrameState
from mechanismlab.kinematics.input_motion import prescribed_motion

MAX_SAMPLES = 4000


def sample_times(t0: float, t1: float, dt: float) -> np.ndarray:
    if dt <= 0:
        raise ValidationError("The time step must be positive.")
    if t1 <= t0:
        raise ValidationError("The sample interval must have a positive duration.")
    count = int(math.floor((t1 - t0) / dt + 1e-9)) + 1
    if count < 2:
        raise ValidationError("The interval must contain at least two samples.")
    if count > MAX_SAMPLES:
        raise ValidationError(
            f"This time step would create {count} samples. Use a larger step or a shorter interval "
            f"(the limit is {MAX_SAMPLES})."
        )
    return t0 + np.arange(count, dtype=float) * dt


def build_series(
    times: np.ndarray,
    theta0_deg: float,
    omega_mag: float,
    rotation_sign: int,
    evaluate: Callable[[float], FrameState] | None = None,
) -> dict[str, np.ndarray]:
    """Build column arrays. ``evaluate`` receives time and may return a frame."""
    theta_deg = []
    wrapped = []
    omega = []
    alpha = []
    x_vals, y_vals = [], []
    vx_vals, vy_vals = [], []
    ax_vals, ay_vals = [], []
    speed, accel = [], []
    has_point = evaluate is not None
    for time in times:
        if evaluate is None:
            theta, signed, ang_acc = prescribed_motion(theta0_deg, omega_mag, rotation_sign, float(time))
            point = None
        else:
            point = evaluate(float(time))
            theta = point.theta_rad
            signed = point.omega_rad_s
            ang_acc = point.alpha_rad_s2
        theta_deg.append(math.degrees(theta))
        wrapped.append(wrap_degrees(math.degrees(theta)))
        omega.append(signed)
        alpha.append(ang_acc)
        if point is not None:
            x_vals.append(point.x_mm if point.x_mm is not None else math.nan)
            y_vals.append(point.y_mm if point.y_mm is not None else math.nan)
            vx_vals.append(point.vx_mm_s if point.vx_mm_s is not None else math.nan)
            vy_vals.append(point.vy_mm_s if point.vy_mm_s is not None else math.nan)
            ax_vals.append(point.ax_mm_s2 if point.ax_mm_s2 is not None else math.nan)
            ay_vals.append(point.ay_mm_s2 if point.ay_mm_s2 is not None else math.nan)
            speed.append(point.speed_mm_s if point.speed_mm_s is not None else math.nan)
            accel.append(point.accel_mm_s2 if point.accel_mm_s2 is not None else math.nan)
    columns: dict[str, np.ndarray] = {
        "time_s": np.asarray(times, dtype=float),
        "theta_unwrapped_deg": np.asarray(theta_deg, dtype=float),
        "theta_wrapped_deg": np.asarray(wrapped, dtype=float),
        "omega_rad_s": np.asarray(omega, dtype=float),
        "alpha_rad_s2": np.asarray(alpha, dtype=float),
    }
    if has_point and x_vals:
        columns.update(
            {
                "x_mm": np.asarray(x_vals, dtype=float),
                "y_mm": np.asarray(y_vals, dtype=float),
                "vx_mm_s": np.asarray(vx_vals, dtype=float),
                "vy_mm_s": np.asarray(vy_vals, dtype=float),
                "ax_mm_s2": np.asarray(ax_vals, dtype=float),
                "ay_mm_s2": np.asarray(ay_vals, dtype=float),
                "speed_mm_s": np.asarray(speed, dtype=float),
                "accel_mm_s2": np.asarray(accel, dtype=float),
            }
        )
    return columns
