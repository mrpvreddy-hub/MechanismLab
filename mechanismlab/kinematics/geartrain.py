"""Gear geometry and train ratios.

External mesh reverses direction. A compound train multiplies the tooth
ratios. An epicyclic train with the ring fixed is solved by the tabular method.
"""

from __future__ import annotations

import math

from mechanismlab.core.exceptions import ConfigurationError


def centre_distance(module: float, teeth_1: float, teeth_2: float) -> float:
    return module * (teeth_1 + teeth_2) / 2.0


def helical_centre_distance(normal_module: float, teeth_1: float, teeth_2: float, helix_deg: float) -> float:
    cosine = math.cos(math.radians(helix_deg))
    if cosine <= 1e-6:
        raise ConfigurationError("The helix angle is too close to 90°.")
    return normal_module * (teeth_1 + teeth_2) / (2.0 * cosine)


def speed_ratio_external(driver_teeth: float, driven_teeth: float) -> float:
    """ω_driven / ω_driver for one external mesh."""
    if driven_teeth <= 0:
        raise ConfigurationError("A gear must have at least one tooth.")
    return -driver_teeth / driven_teeth


def compound_ratio(z1: float, z2: float, z3: float, z4: float) -> float:
    """ω4 / ω1 for two external meshes, with gears 2 and 3 fixed on one shaft."""
    return speed_ratio_external(z1, z2) * speed_ratio_external(z3, z4)


def minimum_pinion_teeth(pressure_deg: float, addendum_factor: float = 1.0) -> int:
    """Smallest pinion that meshes with a rack without interference.

    z_min = 2 k / sin²φ, rounded up. For 20° and full-depth teeth, k = 1, this is 18.
    """
    sine = math.sin(math.radians(pressure_deg))
    if sine <= 1e-6:
        raise ConfigurationError("The pressure angle is too small to define an interference limit.")
    exact = 2.0 * addendum_factor / (sine * sine)
    return int(math.ceil(exact - 1e-9))


def interferes(module: float, teeth_1: float, teeth_2: float, pressure_deg: float) -> bool:
    """True when the wheel addendum reaches past the pinion base-circle tangent."""
    phi = math.radians(pressure_deg)
    r1 = module * teeth_1 / 2.0
    r2 = module * teeth_2 / 2.0
    rb2 = r2 * math.cos(phi)
    addendum = module
    ra2 = r2 + addendum
    if ra2 <= rb2:
        return False
    along_action = math.sqrt(ra2 * ra2 - rb2 * rb2)
    limit = (r1 + r2) * math.sin(phi)
    return along_action > limit + 1e-6


def sliding_velocity(distance_from_pitch: float, omega_1: float, omega_2: float) -> float:
    """External gears: sliding speed is the distance from the pitch point times (ω1 + ω2)."""
    return distance_from_pitch * (abs(omega_1) + abs(omega_2))


def involute_point(base_radius: float, parameter: float) -> tuple[float, float]:
    """Point on the involute unwinding counterclockwise from (base radius, 0)."""
    c = math.cos(parameter)
    s = math.sin(parameter)
    return base_radius * (c + parameter * s), base_radius * (s - parameter * c)


def involute_radius(base_radius: float, parameter: float) -> float:
    return base_radius * math.sqrt(1.0 + parameter * parameter)


def epicycloid_point(pitch_radius: float, generating_radius: float, phi: float) -> tuple[float, float]:
    """Point of a circle rolling outside the pitch circle. φ = 0 sits on the pitch circle."""
    outer = pitch_radius + generating_radius
    roll = outer / generating_radius * phi
    return (
        outer * math.cos(phi) - generating_radius * math.cos(roll),
        outer * math.sin(phi) - generating_radius * math.sin(roll),
    )


def hypocycloid_point(pitch_radius: float, generating_radius: float, phi: float) -> tuple[float, float]:
    """Point of a circle rolling inside the pitch circle."""
    if generating_radius >= pitch_radius:
        raise ConfigurationError("The generating circle must be smaller than the pitch circle.")
    inner = pitch_radius - generating_radius
    roll = inner / generating_radius * phi
    return (
        inner * math.cos(phi) + generating_radius * math.cos(roll),
        inner * math.sin(phi) - generating_radius * math.sin(roll),
    )


def bevel_pitch_angle(teeth_1: float, teeth_2: float, shaft_deg: float) -> float:
    """Pitch-cone angle of the pinion, in degrees."""
    shaft = math.radians(shaft_deg)
    denominator = teeth_2 / teeth_1 + math.cos(shaft)
    if abs(denominator) < 1e-9:
        raise ConfigurationError("These tooth numbers and this shaft angle do not define a pitch cone.")
    return math.degrees(math.atan(math.sin(shaft) / denominator))


def worm_ratio(starts: float, wheel_teeth: float) -> float:
    """ω_wheel / ω_worm."""
    if wheel_teeth <= 0 or starts <= 0:
        raise ConfigurationError("Worm starts and wheel teeth must be positive.")
    return starts / wheel_teeth


def worm_lead(starts: float, axial_module: float) -> float:
    return starts * math.pi * axial_module


def epicyclic_ring_fixed(sun: float, planet: float, ring: float, omega_sun: float) -> tuple[float, float]:
    """Carrier and planet speeds when the ring is fixed and the sun is the input.

    The tabular method gives ω_carrier / ω_sun = z_sun / (z_sun − z_ring).
    """
    if int(round(ring)) != int(round(sun + 2 * planet)):
        raise ConfigurationError(
            "The ring, sun and planet do not mesh on one centre. The ring must equal the sun plus twice the planet."
        )
    if abs(sun - ring) < 1e-9:
        raise ConfigurationError("The sun and the ring cannot have the same tooth number.")
    carrier = omega_sun * sun / (sun - ring)
    relative_sun = omega_sun - carrier
    planet_speed = carrier - (sun / planet) * relative_sun
    return carrier, planet_speed
