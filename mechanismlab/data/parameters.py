"""Parameter specifications. Defaults are checked against their limits at import."""

from __future__ import annotations


def P(
    key: str,
    label: str,
    unit: str,
    value: float,
    minimum: float,
    maximum: float,
    step: float,
    description: str,
    integer: bool = False,
) -> dict:
    if integer:
        value = float(int(round(value)))
    if not minimum - 1e-9 <= value <= maximum + 1e-9:
        raise ValueError(f"{key} default {value} is outside {minimum} to {maximum}")
    return {
        "key": key,
        "label": label,
        "unit": unit,
        "value": float(value),
        "minimum": float(minimum),
        "maximum": float(maximum),
        "step": float(step),
        "description": description,
        "integer": bool(integer),
    }


def spin(theta: float = 30.0) -> list[dict]:
    return [
        P(
            "omega_rad_s",
            "Input angular velocity",
            "rad/s",
            2.0,
            0.2,
            20.0,
            0.1,
            "Magnitude of the prescribed input speed. The rotation-direction control sets the sign.",
        ),
        P(
            "theta0_deg",
            "Initial input angle",
            "deg",
            theta,
            0.0,
            360.0,
            1.0,
            "Input angle at t = 0, measured from the positive x-axis.",
        ),
    ]


def inspect() -> list[dict]:
    return [
        P("offset_x_mm", "Horizontal offset", "mm", 0.0, -200.0, 200.0, 1.0, "Stored for the component view."),
        P("offset_y_mm", "Vertical offset", "mm", 0.0, -200.0, 200.0, 1.0, "Stored for the component view."),
        *spin(0.0),
    ]


def four_bar(crank: float, coupler: float, output: float, fixed: float, theta: float = 30.0) -> list[dict]:
    return [
        P("crank_mm", "Crank length", "mm", crank, 10, 500, 1, "Side link used as the reference input."),
        P("coupler_mm", "Coupler length", "mm", coupler, 20, 2000, 1, "Link opposite the frame."),
        P("output_mm", "Output link length", "mm", output, 10, 2000, 1, "Other side link."),
        P("fixed_mm", "Fixed link length", "mm", fixed, 20, 2000, 1, "Distance between the fixed pivots."),
        *spin(theta),
    ]


def slider(crank: float, rod: float, extra: list[dict] | None = None) -> list[dict]:
    rows = [
        P("crank_mm", "Crank length", "mm", crank, 10, 250, 1, "Throw of the crank."),
        P("rod_mm", "Connecting-rod length", "mm", rod, 20, 800, 1, "Length of the coupler."),
    ]
    if extra:
        rows.extend(extra)
    rows.extend(spin())
    return rows


def cam_speed() -> list[dict]:
    return [
        P("cam_rpm", "Cam speed", "rpm", 60, 5, 600, 1, "Camshaft speed."),
        P("theta0_deg", "Initial cam angle", "deg", 0, 0, 360, 1, "Cam angle at t = 0."),
    ]


def cam_angles(lift: float = 20) -> list[dict]:
    return [
        P("lift_mm", "Follower lift", "mm", lift, 2, 80, 0.5, "Rise of the follower."),
        P("rise_deg", "Rise angle", "deg", 120, 0, 360, 1, "Cam angle for the outward stroke."),
        P("dwell_deg", "Dwell after rise", "deg", 60, 0, 360, 1, "Cam angle spent at full lift."),
        P("return_deg", "Return angle", "deg", 120, 0, 360, 1, "Cam angle for the return stroke."),
        P(
            "outer_dwell_deg",
            "Outer dwell",
            "deg",
            60,
            0,
            360,
            1,
            "Remaining dwell. The four angles must sum to 360°.",
        ),
    ]


def shaft_speed(rpm: float = 120) -> list[dict]:
    return [
        P("shaft_rpm", "Input shaft speed", "rpm", rpm, 10, 1500, 5, "Input speed. Direction is set separately."),
        P("theta0_deg", "Initial input angle", "deg", 0, 0, 360, 1, "Input angle at t = 0."),
    ]


def teeth(key: str, label: str, value: int, minimum: int = 8, maximum: int = 200) -> dict:
    return P(key, label, "teeth", value, minimum, maximum, 1, label + ".", integer=True)
