"""Prescribed input motion shared by the dial and by kinematic models.

The input angle is measured from the positive x-axis, positive counterclockwise.
Rotation direction selects the sign. Playback time always increases while the
animation plays forward; the reverse-step control decreases time.
"""

from __future__ import annotations

import math

from mechanismlab.core.exceptions import ValidationError
from mechanismlab.core.formatting import fmt, wrap_degrees
from mechanismlab.core.solution import WorkedSolution


def input_omega(params: dict[str, float]) -> tuple[float, str]:
    """Return the input-speed magnitude in rad/s and a short description of its source."""
    if "omega_rad_s" in params:
        omega = float(params["omega_rad_s"])
        source = "the angular-velocity parameter"
    elif "cam_rpm" in params:
        omega = float(params["cam_rpm"]) * 2.0 * math.pi / 60.0
        source = f"the cam speed {fmt(params['cam_rpm'])} rpm"
    elif "shaft_rpm" in params:
        omega = float(params["shaft_rpm"]) * 2.0 * math.pi / 60.0
        source = f"the shaft speed {fmt(params['shaft_rpm'])} rpm"
    else:
        raise ValidationError("This topic has no input-speed parameter.")
    if omega <= 0:
        raise ValidationError("Input speed must be positive. Use the rotation-direction control to reverse it.")
    return omega, source


def revolution_period(omega_mag: float) -> float:
    if omega_mag <= 0:
        raise ValidationError("Input speed must be positive.")
    return 2.0 * math.pi / omega_mag


def prescribed_motion(
    theta0_deg: float, omega_mag: float, rotation_sign: int, time_s: float
) -> tuple[float, float, float]:
    """Return (theta_rad, signed_omega, alpha). Alpha is zero for a constant input speed."""
    if omega_mag < 0:
        raise ValidationError("Angular-velocity magnitude cannot be negative.")
    if rotation_sign not in (-1, 1):
        raise ValidationError("Rotation direction must be +1 (counterclockwise) or −1 (clockwise).")
    if not math.isfinite(time_s) or not math.isfinite(theta0_deg):
        raise ValidationError("Time and the initial angle must be finite.")
    omega = rotation_sign * omega_mag
    theta = math.radians(theta0_deg) + omega * time_s
    return theta, omega, 0.0


def input_solution(
    theta0_deg: float,
    omega_mag: float,
    rotation_sign: int,
    time_s: float,
    speed_source: str,
) -> WorkedSolution:
    theta, omega, alpha = prescribed_motion(theta0_deg, omega_mag, rotation_sign, time_s)
    wrapped = wrap_degrees(math.degrees(theta))
    sense = "counterclockwise" if rotation_sign > 0 else "clockwise"
    return WorkedSolution(
        title="Prescribed input motion",
        inputs=[
            ("Initial angle θ0", f"{fmt(theta0_deg)}°"),
            ("Speed magnitude ω", f"{fmt(omega_mag, 4)} rad/s from {speed_source}"),
            ("Rotation sense", sense),
            ("Time t", f"{fmt(time_s, 4)} s"),
        ],
        equations=[
            "θ = θ0 + Ω t",
            "Ω = +ω for counterclockwise rotation and Ω = −ω for clockwise rotation.",
            "α = dΩ/dt = 0 while the input speed is held constant.",
        ],
        substitution=[
            f"Ω = {fmt(omega, 4)} rad/s",
            f"θ = {fmt(theta0_deg)}° + ({fmt(omega, 4)} rad/s)({fmt(time_s, 4)} s)",
        ],
        intermediate=[
            f"Unwrapped input angle = {fmt(math.degrees(theta), 4)}°",
            f"Wrapped input position = {fmt(wrapped, 4)}°",
        ],
        final_answer=(
            f"Input position = {fmt(wrapped, 3)}°, "
            f"input angular velocity = {fmt(omega, 4)} rad/s, "
            f"input angular acceleration = {fmt(alpha)} rad/s²."
        ),
        notes=[
            "This is the prescribed input only. Output position, velocity and acceleration "
            "appear when that mechanism's model is registered and tested."
        ],
        ok=True,
    )
