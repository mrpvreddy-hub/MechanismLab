"""Follower motion laws and radial-cam profile geometry.

Angles that bound the rise, dwell, return and outer dwell are in degrees.
Derivatives ds/dφ use φ in radians, so a velocity is (ds/dφ) ω.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from mechanismlab.core.exceptions import ConfigurationError


@dataclass
class FollowerState:
    displacement: float
    velocity: float
    acceleration: float
    ds_dphi: float
    d2s_dphi2: float
    segment: str


def _rise(law: int, lift: float, beta: float, phi: float) -> tuple[float, float, float]:
    """Displacement and φ-derivatives on a rise of length ``beta`` radians."""
    if beta <= 1e-8:
        return 0.0, 0.0, 0.0
    if law == 0:
        return lift * phi / beta, lift / beta, 0.0
    if law == 1:
        angle = math.pi * phi / beta
        half = 0.5 * lift
        scale = math.pi / beta
        return (
            half * (1.0 - math.cos(angle)),
            half * scale * math.sin(angle),
            half * scale * scale * math.cos(angle),
        )
    if law == 2:
        half = 0.5 * beta
        if phi <= half:
            return (
                2.0 * lift * (phi / beta) ** 2,
                4.0 * lift * phi / beta**2,
                4.0 * lift / beta**2,
            )
        remaining = beta - phi
        return (
            lift * (1.0 - 2.0 * (remaining / beta) ** 2),
            4.0 * lift * remaining / beta**2,
            -4.0 * lift / beta**2,
        )
    raise ConfigurationError("The motion law must be 0, 1 or 2.")


def follower_state(
    law: int,
    lift: float,
    rise_deg: float,
    dwell_deg: float,
    return_deg: float,
    outer_deg: float,
    theta: float,
    omega: float,
) -> FollowerState:
    rise = math.radians(rise_deg)
    dwell = math.radians(dwell_deg)
    ret = math.radians(return_deg)
    outer = math.radians(outer_deg)
    total = rise + dwell + ret + outer
    if total <= 1e-8:
        raise ConfigurationError("The cam intervals sum to zero.")
    phi = math.fmod(theta, total)
    if phi < 0:
        phi += total
    if phi < rise:
        s, ds, d2s = _rise(law, lift, rise, phi)
        name = "rise"
    elif phi < rise + dwell:
        s, ds, d2s = lift, 0.0, 0.0
        name = "dwell"
    elif phi < rise + dwell + ret:
        local = phi - rise - dwell
        sr, dsr, d2sr = _rise(law, lift, ret, local)
        s, ds, d2s = lift - sr, -dsr, -d2sr
        name = "return"
    else:
        s, ds, d2s = 0.0, 0.0, 0.0
        name = "outer dwell"
    return FollowerState(s, ds * omega, d2s * omega * omega, ds, d2s, name)


def pressure_angle(base: float, state: FollowerState) -> float:
    radius = base + state.displacement
    if radius <= 1e-9:
        raise ConfigurationError("The cam radius has collapsed.")
    return math.degrees(math.atan2(abs(state.ds_dphi), radius))


def knife_radius(base: float, displacement: float) -> float:
    return base + displacement


def roller_pitch_radius(base: float, roller: float, displacement: float) -> float:
    return base + roller + displacement


def pitch_curvature(pitch_radius: float, ds: float, d2s: float) -> float:
    """Signed radius of curvature of the pitch curve. Positive means the centre lies inward."""
    numerator = (pitch_radius * pitch_radius + ds * ds) ** 1.5
    denominator = pitch_radius * pitch_radius + 2.0 * ds * ds - pitch_radius * d2s
    if abs(denominator) < 1e-9:
        return math.inf
    return numerator / denominator


def roller_profile_point(phi: float, pitch_radius: float, ds: float, d2s: float, roller: float) -> tuple[float, float]:
    """Cam-surface point, one roller radius inward along the pitch-curve normal.

    At a dwell the point is radial and its distance from the cam centre is the pitch radius minus the roller radius.
    """
    if roller <= 0:
        raise ConfigurationError("The roller radius must be positive.")
    curvature = pitch_curvature(pitch_radius, ds, d2s)
    if math.isfinite(curvature) and abs(curvature) <= roller:
        raise ConfigurationError(
            "The roller is larger than the local radius of the pitch curve, so the profile undercuts. "
            "Increase the base circle or use a smaller roller."
        )
    px = pitch_radius * math.cos(phi)
    py = pitch_radius * math.sin(phi)
    tx = ds * math.cos(phi) - pitch_radius * math.sin(phi)
    ty = ds * math.sin(phi) + pitch_radius * math.cos(phi)
    length = math.hypot(tx, ty)
    if length < 1e-9:
        raise ConfigurationError("The pitch curve has a stationary point the roller cannot follow.")
    nx, ny = -ty / length, tx / length
    if nx * px + ny * py > 0:
        nx, ny = -nx, -ny
    return px + roller * nx, py + roller * ny


def flat_profile_point(phi: float, base: float, state: FollowerState) -> tuple[float, float]:
    """Envelope point of a radial flat face. The face stands at base + s from the cam centre."""
    if not flat_face_curvature_ok(base, state):
        raise ConfigurationError(
            "The flat face cannot follow this law: the cam would have to be concave. "
            "Increase the base circle or reduce the lift."
        )
    radius = base + state.displacement
    radial_x, radial_y = math.cos(phi), math.sin(phi)
    tangential_x, tangential_y = -math.sin(phi), math.cos(phi)
    offset = state.ds_dphi
    return (
        radius * radial_x + offset * tangential_x,
        radius * radial_y + offset * tangential_y,
    )


def flat_face_offset(state: FollowerState) -> float:
    """Distance from the follower stem to the contact point, in millimetres."""
    return state.ds_dphi


def flat_face_curvature_ok(base: float, state: FollowerState) -> bool:
    """A flat face can follow the law while base + s + d²s/dφ² stays positive."""
    return base + state.displacement + state.d2s_dphi2 > 1e-6
