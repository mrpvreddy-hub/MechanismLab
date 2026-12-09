"""Analytical rotating crank used to prove the animation and graph pipeline.

A point fixed on a link rotating at constant ω about the origin has

    position      (r cos θ, r sin θ)
    velocity      (−r ω sin θ, r ω cos θ)
    acceleration  (−r ω² cos θ, −r ω² sin θ)

with θ = θ0 + Ω t. The acceleration is centripetal. Tangential acceleration
is zero because Ω is constant. Vector lengths on screen are display scales;
the components above are the values reported in the results and the CSV file.
"""

from __future__ import annotations

import math

from mechanismlab.kinematics.frames import FrameState, Pivot, ScalarReadout, Segment, VectorMark
from mechanismlab.kinematics.input_motion import prescribed_motion


class VerificationCrank:
    """Single rotating link. This is not a syllabus mechanism."""

    code = "pipeline-check"
    name = "Animation pipeline check"

    def __init__(self, params: dict[str, float]):
        self.params = params

    def evaluate(
        self, time_s: float, theta0_deg: float, omega_mag: float, rotation_sign: int
    ) -> FrameState:
        radius = float(self.params["crank_mm"])
        theta, omega, alpha = prescribed_motion(theta0_deg, omega_mag, rotation_sign, time_s)
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)
        x = radius * cos_t
        y = radius * sin_t
        vx = -radius * omega * sin_t
        vy = radius * omega * cos_t
        ax = -radius * omega * omega * cos_t
        ay = -radius * omega * omega * sin_t
        speed = abs(radius * omega)
        normal = radius * omega * omega
        tangential = abs(radius * alpha)
        return FrameState(
            time_s=time_s,
            theta_rad=theta,
            omega_rad_s=omega,
            alpha_rad_s2=alpha,
            message=(
                "Verified rotating crank. The point at radius r has speed rω and "
                "centripetal acceleration rω². This view checks the laboratory pipeline; "
                "it is not one of the syllabus mechanisms."
            ),
            presentation="model",
            links=[Segment("Crank", 0.0, 0.0, x, y, "input")],
            pivots=[Pivot("O", 0.0, 0.0, True), Pivot("A", x, y, False)],
            vectors=[
                VectorMark("vA", x, y, vx, vy, "velocity"),
                VectorMark("aA", x, y, ax, ay, "acceleration"),
            ],
            scalars=[
                ScalarReadout("x", "Point A, x", x, "mm"),
                ScalarReadout("y", "Point A, y", y, "mm"),
                ScalarReadout("speed", "Speed of A", speed, "mm/s"),
                ScalarReadout("an", "Centripetal acceleration", normal, "mm/s²"),
                ScalarReadout("at", "Tangential acceleration", tangential, "mm/s²"),
            ],
            trace_x_mm=x,
            trace_y_mm=y,
            x_mm=x,
            y_mm=y,
            vx_mm_s=vx,
            vy_mm_s=vy,
            ax_mm_s2=ax,
            ay_mm_s2=ay,
            speed_mm_s=speed,
            accel_mm_s2=math.hypot(ax, ay),
        )
