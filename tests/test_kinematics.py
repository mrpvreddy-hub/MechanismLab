"""Phase 1 calculation tests. Each asserted number is an independent evaluation."""

import math

import numpy as np
import pytest

from mechanismlab.animation import Playback
from mechanismlab.core.exceptions import ConfigurationError, ConvergenceError, ValidationError
from mechanismlab.geometry.circles import circle_intersections, solve_nonlinear
from mechanismlab.kinematics.checks import derived_solutions
from mechanismlab.kinematics.dof import planar_mobility, spatial_mobility
from mechanismlab.kinematics.gears import annular_mesh, cam_angle_sum, reverted_tooth_sums, spur_centre_distance
from mechanismlab.kinematics.grashof import classify_four_bar
from mechanismlab.kinematics.input_motion import input_omega, prescribed_motion
from mechanismlab.kinematics.quick_return import slotted_lever_timing, whitworth_proportion
from mechanismlab.kinematics.verification import VerificationCrank
from mechanismlab.plotting.series import build_series, sample_times


def test_planar_mobility_four_bar():
    result = planar_mobility(4, 4, 0)
    assert result.final_answer.startswith("F = 1")
    assert "3(4 − 1) − 2(4) − 0" in result.substitution[0]


def test_planar_mobility_locked_triangle():
    assert planar_mobility(3, 3, 0).final_answer.startswith("F = 0")


def test_spatial_revolute_arm():
    assert spatial_mobility(2, 1).final_answer.startswith("F = 1")


def test_mobility_rejects_a_fraction():
    with pytest.raises(ValidationError):
        planar_mobility(4.2, 4, 0)


def test_grashof_classes():
    assert "crank-rocker" in classify_four_bar(60, 250, 280, 200).final_answer.lower() or "Crank-rocker" in classify_four_bar(60, 250, 280, 200).final_answer
    rocker = classify_four_bar(120, 200, 50, 180)
    assert "rocker-crank" in rocker.final_answer.lower()
    assert "double crank" in classify_four_bar(80, 70, 75, 30).final_answer.lower()
    assert "double rocker" in classify_four_bar(100, 40, 90, 80).final_answer.lower()
    assert "triple rocker" in classify_four_bar(50, 60, 70, 150).final_answer.lower()
    assert "Parallelogram" in classify_four_bar(150, 900, 150, 900).final_answer
    assert classify_four_bar(10, 20, 30, 100).ok is False
    assert classify_four_bar(50, 50, 50, 150).ok is False


def test_slotted_lever_time_ratio_known_case():
    result = slotted_lever_timing(50, 100)
    assert result.ok
    assert "2" in result.final_answer
    assert result.final_answer.startswith("Time of cutting")


def test_slotted_lever_rejects_whitworth_proportion():
    assert slotted_lever_timing(80, 40).ok is False


def test_whitworth_proportion():
    assert whitworth_proportion(80, 40).ok is True
    assert whitworth_proportion(40, 80).ok is False


def test_spur_centre_distance():
    result = spur_centre_distance(4, 20, 40)
    assert result.final_answer.endswith("120 mm.")


def test_reverted_and_annular_identities():
    assert reverted_tooth_sums(20, 40, 30, 30).ok is True
    assert reverted_tooth_sums(20, 40, 30, 40).ok is False
    assert annular_mesh(20, 30, 80).ok is True
    assert annular_mesh(20, 30, 70).ok is False


def test_cam_angles_and_prime_circle_via_dispatcher():
    ok = cam_angle_sum(120, 60, 120, 60)
    assert ok.ok is True
    bad = cam_angle_sum(120, 60, 120, 50)
    assert bad.ok is False
    solutions = derived_solutions(
        "cam_roller",
        {
            "base_mm": 40,
            "roller_mm": 8,
            "rise_deg": 120,
            "dwell_deg": 60,
            "return_deg": 120,
            "outer_dwell_deg": 60,
        },
    )
    text = "\n".join(item.final_answer for item in solutions)
    assert "48" in text


def test_circle_intersection_known_points():
    first, second = circle_intersections(0, 0, 1, 1, 0, 1)
    points = sorted((round(p[1], 6) for p in (first, second)))
    assert points == [round(-math.sqrt(3) / 2, 6), round(math.sqrt(3) / 2, 6)]
    tangent, again = circle_intersections(0, 0, 1, 2, 0, 1)
    assert tangent == pytest.approx(again)
    assert tangent == pytest.approx((1, 0))


def test_circle_miss_is_reported():
    with pytest.raises(ConfigurationError):
        circle_intersections(0, 0, 1, 5, 0, 1)


def test_scipy_root_matches_the_intersection():
    def residual(guess):
        x, y = guess
        return (x * x + y * y - 1, (x - 1) ** 2 + y * y - 1)

    found = solve_nonlinear(residual, np.array([0.4, 0.9]))
    assert found[0] == pytest.approx(0.5, abs=1e-8)
    assert abs(found[1]) == pytest.approx(math.sqrt(3) / 2, abs=1e-8)


def test_scipy_reports_failure():
    with pytest.raises(ConvergenceError):
        solve_nonlinear(lambda guess: (math.exp(guess[0]),), np.array([0.0]))


def test_prescribed_motion_clockwise():
    theta, omega, alpha = prescribed_motion(0, 2, -1, 0.1)
    assert omega == -2
    assert alpha == 0
    assert theta == pytest.approx(-0.2)
    assert input_omega({"cam_rpm": 60})[0] == pytest.approx(2 * math.pi)


def test_verification_crank_at_zero():
    frame = VerificationCrank({"crank_mm": 80}).evaluate(0, 0, 2, 1)
    assert frame.x_mm == pytest.approx(80)
    assert frame.y_mm == pytest.approx(0)
    assert frame.vx_mm_s == pytest.approx(0)
    assert frame.vy_mm_s == pytest.approx(160)
    assert frame.ax_mm_s2 == pytest.approx(-320)
    assert frame.ay_mm_s2 == pytest.approx(0)
    assert frame.speed_mm_s == pytest.approx(160)
    assert frame.accel_mm_s2 == pytest.approx(320)


def test_verification_matches_finite_difference():
    model = VerificationCrank({"crank_mm": 80})
    dt = 1e-4
    before = model.evaluate(0.2 - dt, 10, 2, 1)
    after = model.evaluate(0.2 + dt, 10, 2, 1)
    mid = model.evaluate(0.2, 10, 2, 1)
    vx = (after.x_mm - before.x_mm) / (2 * dt)
    vy = (after.y_mm - before.y_mm) / (2 * dt)
    assert vx == pytest.approx(mid.vx_mm_s, rel=1e-4)
    assert vy == pytest.approx(mid.vy_mm_s, rel=1e-4)


def test_series_columns_and_sample_limit():
    times = sample_times(0, 1, 0.25)
    columns = build_series(times, 0, 2, 1, None)
    assert list(columns) == [
        "time_s",
        "theta_unwrapped_deg",
        "theta_wrapped_deg",
        "omega_rad_s",
        "alpha_rad_s2",
    ]
    assert len(columns["time_s"]) == 5
    with pytest.raises(ValidationError):
        sample_times(0, 10, 0.0001)


def test_playback_loop_and_single_cycle():
    clock = Playback()
    clock.set_period(2)
    clock.set_mode("loop")
    clock.play()
    clock.advance_wall(2.5)
    assert clock.time_s == pytest.approx(0.5)
    clock.stop()
    clock.set_mode("single")
    clock.play()
    clock.advance_wall(5)
    assert clock.time_s == pytest.approx(2)
    assert clock.playing is False
    clock.step_back()
    assert clock.time_s == pytest.approx(1.98)
