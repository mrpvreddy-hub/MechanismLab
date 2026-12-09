"""Cam laws and gear trains. A topic is validated only when one of these checks passes."""

import math

import pytest

from mechanismlab.core.exceptions import ConfigurationError
from mechanismlab.kinematics.cams import (
    flat_face_offset,
    follower_state,
    knife_radius,
    roller_pitch_radius,
    roller_profile_point,
)
from mechanismlab.kinematics.geartrain import (
    bevel_pitch_angle,
    centre_distance,
    compound_ratio,
    epicyclic_ring_fixed,
    epicycloid_point,
    helical_centre_distance,
    hypocycloid_point,
    interferes,
    involute_point,
    involute_radius,
    minimum_pinion_teeth,
    sliding_velocity,
    speed_ratio_external,
    worm_lead,
    worm_ratio,
)


def _shm(theta, omega=1.0, lift=24.0, rise=120.0):
    return follower_state(1, lift, rise, 60, 120, 60, theta, omega)


def test_shm_mid_rise_velocity_and_zero_acceleration():
    beta = math.radians(120)
    mid = _shm(beta / 2)
    assert mid.displacement == pytest.approx(12.0)
    assert mid.velocity == pytest.approx(12.0 * math.pi / beta)
    assert mid.acceleration == pytest.approx(0.0, abs=1e-9)
    # The same velocity from a central difference of the displacement.
    step = 1e-5
    ahead, behind = _shm(beta / 2 + step), _shm(beta / 2 - step)
    numeric = (ahead.displacement - behind.displacement) / (2 * step)
    assert mid.velocity == pytest.approx(numeric, rel=1e-4)


def test_uniform_velocity_is_straight_with_zero_acceleration():
    beta = math.radians(120)
    mid = follower_state(0, 24, 120, 60, 120, 60, beta / 2, 1.0)
    assert mid.displacement == pytest.approx(12.0)
    assert mid.velocity == pytest.approx(24.0 / beta)
    assert mid.acceleration == pytest.approx(0.0)


def test_parabolic_motion_peaks_at_mid_rise_and_reverses_acceleration():
    beta = math.radians(120)
    lift, omega = 24.0, 1.0
    mid = follower_state(2, lift, 120, 60, 120, 60, beta / 2, omega)
    before = follower_state(2, lift, 120, 60, 120, 60, beta / 2 - 1e-4, omega)
    after = follower_state(2, lift, 120, 60, 120, 60, beta / 2 + 1e-4, omega)
    assert mid.displacement == pytest.approx(lift / 2)
    assert mid.velocity == pytest.approx(2 * lift * omega / beta)
    assert before.acceleration == pytest.approx(4 * lift * omega**2 / beta**2)
    assert after.acceleration == pytest.approx(-4 * lift * omega**2 / beta**2)


def test_knife_and_roller_radii_at_zero_and_full_lift():
    assert knife_radius(40, 0) == 40
    assert knife_radius(40, 22) == 62
    dwell = follower_state(1, 22, 120, 60, 120, 60, math.radians(150), 1.0)
    assert dwell.segment == "dwell"
    assert dwell.ds_dphi == pytest.approx(0.0)
    pitch = roller_pitch_radius(40, 8, dwell.displacement)
    point = roller_profile_point(0.4, pitch, dwell.ds_dphi, dwell.d2s_dphi2, 8)
    assert math.hypot(*point) == pytest.approx(pitch - 8)
    assert math.dist(point, (pitch * math.cos(0.4), pitch * math.sin(0.4))) == pytest.approx(8)


def test_flat_face_offset_is_zero_when_the_slope_is_zero():
    dwell = follower_state(1, 20, 120, 60, 120, 60, math.radians(150), 1.0)
    assert flat_face_offset(dwell) == pytest.approx(0.0)
    mid = follower_state(1, 20, 120, 60, 120, 60, math.radians(60), 1.0)
    assert abs(flat_face_offset(mid)) > 1.0


def test_a_large_roller_on_a_small_cam_is_refused():
    state = follower_state(1, 80, 40, 20, 40, 20, 0.0, 1.0)
    pitch = roller_pitch_radius(15, 20, state.displacement)
    with pytest.raises(ConfigurationError):
        roller_profile_point(0.0, pitch, state.ds_dphi, state.d2s_dphi2, 20)


def test_spur_ratio_centre_distance_and_helical_and_bevel():
    assert speed_ratio_external(20, 40) == pytest.approx(-0.5)
    assert centre_distance(4, 20, 40) == pytest.approx(120)
    helical = helical_centre_distance(4, 20, 40, 15)
    assert helical == pytest.approx(4 * 60 / (2 * math.cos(math.radians(15))))
    assert helical > 120
    assert bevel_pitch_angle(20, 40, 90) == pytest.approx(math.degrees(math.atan(0.5)))


def test_compound_train_and_epicyclic_table_and_worm():
    assert compound_ratio(20, 50, 20, 50) == pytest.approx(0.16)
    carrier, planet = epicyclic_ring_fixed(20, 30, 80, 3.0)
    assert carrier / 3.0 == pytest.approx(-1.0 / 3.0)
    assert carrier == pytest.approx(-1.0)
    assert planet == pytest.approx(-1.0 - (20 / 30) * 4.0)
    with pytest.raises(ConfigurationError):
        epicyclic_ring_fixed(20, 30, 70, 1.0)
    assert worm_ratio(2, 40) == pytest.approx(0.05)
    assert worm_lead(2, 4) == pytest.approx(8 * math.pi)


def test_interference_limit_sliding_and_tooth_curves():
    assert minimum_pinion_teeth(20) == 18
    assert interferes(1, 12, 40, 20)
    assert not interferes(1, 18, 40, 20)
    assert sliding_velocity(0, 2, -1) == pytest.approx(0.0)
    assert sliding_velocity(10, 2, -1) == pytest.approx(30.0)
    base = 40 * math.cos(math.radians(20))
    assert involute_radius(base, 0) == pytest.approx(base)
    assert involute_point(base, 0) == pytest.approx((base, 0))
    assert involute_radius(base, math.tan(math.radians(20))) == pytest.approx(40)
    assert epicycloid_point(40, 10, 0) == pytest.approx((40, 0))
    assert hypocycloid_point(40, 10, 0) == pytest.approx((40, 0))
