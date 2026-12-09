"""Known solutions for the linkage, cam-free analysis and joint models."""

import math

import pytest

from mechanismlab.data.catalog import MECHANISMS
from mechanismlab.kinematics.analysis import (
    ackermann_inner,
    coriolis,
    double_hooke,
    hooke_ratio,
    ideal_inner_angle,
)
from mechanismlab.kinematics.fourbar import analyse_four_bar, instantaneous_centres
from mechanismlab.kinematics.machines import oldham, scotch_yoke, slotted_lever
from mechanismlab.kinematics.slider_crank import analyse_slider_crank
from mechanismlab.kinematics.straight import peaucellier, scott_russell
from mechanismlab.models.registry import VALIDATED, model_for


def _at(code: str, theta_deg: float, omega: float = 2.0):
    item = next(row for row in MECHANISMS if row["code"] == code)
    params = {param["key"]: param["value"] for param in item["params"]}
    params["theta0_deg"] = theta_deg
    model = model_for(code, params)
    assert model is not None
    return model.evaluate(0.0, theta_deg, omega, 1), params


def test_every_validated_topic_has_a_model_and_the_rest_do_not():
    codes = {item["code"] for item in MECHANISMS}
    assert VALIDATED <= codes
    for item in MECHANISMS:
        params = {param["key"]: param["value"] for param in item["params"]}
        model = model_for(item["code"], params)
        if item["code"] in VALIDATED:
            assert item["status"] == "validated"
            frame = model.evaluate(0.0, float(params.get("theta0_deg", 0.0)), 2.0, 1)
            assert frame.presentation == "model"
            assert frame.valid
        else:
            assert item["status"] == "not_started"
            assert model is None


def test_hart_tracer_stays_on_a_vertical_line():
    from mechanismlab.kinematics.straight import hart

    points = [hart(220, 100, math.radians(deg), 2.0) for deg in (95, 110, 130, 140)]
    line = points[0]["line_x"]
    assert [item["tracer"][0] for item in points] == pytest.approx([line] * 4)
    assert max(item["tracer"][1] for item in points) - min(item["tracer"][1] for item in points) > 20
    sample = points[1]
    assert math.hypot(sample["A"][0] - sample["B"][0], sample["A"][1] - sample["B"][1]) == pytest.approx(220)
    assert math.hypot(sample["B"][0] - sample["C"][0], sample["B"][1] - sample["C"][1]) == pytest.approx(100)
    step = 1e-5
    angle = math.radians(110)
    ahead = hart(220, 100, angle + step, 0.0)
    behind = hart(220, 100, angle - step, 0.0)
    numeric = (ahead["tracer"][1] - behind["tracer"][1]) / (2 * step) * 2.0
    assert sample["v"][1] == pytest.approx(numeric, rel=1e-3)


def test_klein_chord_matches_piston_acceleration():
    from mechanismlab.kinematics.slider_crank import analyse_slider_crank, klein_construction

    solved = analyse_slider_crank(75, 300, math.radians(40), 2.0)
    figure = klein_construction(solved)
    assert figure.stroke_point is not None
    assert solved.slider_a == pytest.approx(-(2.0 ** 2) * figure.stroke_point[0])
    assert solved.slider_v == pytest.approx(-2.0 * figure.foot[1])


def test_slider_crank_dead_centre_and_derivative():
    solved = analyse_slider_crank(75, 300, 0.0, 2.0)
    assert solved.slider_x == pytest.approx(375.0)
    assert solved.slider_v == pytest.approx(0.0, abs=1e-9)
    # a = −ω² r (1 + r/l) at the outer dead centre.
    assert solved.slider_a == pytest.approx(-(4.0) * 75.0 * (1.0 + 75.0 / 300.0))
    # Analytical velocity matches a central difference of the position.
    step = 1e-4
    ahead = analyse_slider_crank(75, 300, 0.4 + step, 2.0)
    behind = analyse_slider_crank(75, 300, 0.4 - step, 2.0)
    numeric = (ahead.slider_x - behind.slider_x) / (2 * step) * 2.0
    assert analyse_slider_crank(75, 300, 0.4, 2.0).slider_v == pytest.approx(numeric, rel=1e-4)


def test_four_bar_closure_parallelogram_and_velocity():
    loco = analyse_four_bar(150, 900, 150, 900, math.radians(20), 2.0)
    assert loco.bx == pytest.approx(900 + 150 * math.cos(math.radians(20)))
    assert loco.by == pytest.approx(150 * math.sin(math.radians(20)))
    assert loco.omega3 == pytest.approx(0.0)
    assert loco.omega4 == pytest.approx(2.0)
    beam = analyse_four_bar(60, 250, 280, 200, math.radians(40), 2.0)
    assert math.hypot(beam.bx - beam.ax, beam.by - beam.ay) == pytest.approx(250, abs=1e-6)
    assert math.hypot(beam.bx - 200, beam.by) == pytest.approx(280, abs=1e-6)
    step = 1e-5
    ahead = analyse_four_bar(60, 250, 280, 200, math.radians(40) + step, 2.0)
    behind = analyse_four_bar(60, 250, 280, 200, math.radians(40) - step, 2.0)
    numeric = (ahead.theta4 - behind.theta4) / (2 * step) * 2.0
    assert beam.omega4 == pytest.approx(numeric, rel=1e-3)
    # Acceleration of the output angle matches a difference of the angular velocity.
    fast = analyse_four_bar(60, 250, 280, 200, math.radians(40) + step, 2.0).omega4
    slow = analyse_four_bar(60, 250, 280, 200, math.radians(40) - step, 2.0).omega4
    assert beam.alpha4 == pytest.approx((fast - slow) / (2 * step) * 2.0, rel=2e-2)
    i13, i24 = instantaneous_centres(beam, 200)
    assert i13 is not None and i24 is not None
    d12 = math.hypot(i24[0], i24[1])
    d14 = math.hypot(i24[0] - 200, i24[1])
    assert abs(beam.omega2 / beam.omega4) == pytest.approx(d14 / d12, rel=1e-3)


def test_slotted_lever_stops_at_the_tangent_position():
    ratio = 50 / 100
    extreme = math.acos(ratio)
    solved = slotted_lever(50, 100, 300, extreme, 2.0)
    assert solved.omega == pytest.approx(0.0, abs=1e-8)
    moving = slotted_lever(50, 100, 300, math.radians(90), 2.0)
    assert abs(moving.omega) > 0.1


def test_scotch_trammel_and_oldham():
    top = scotch_yoke(60, math.pi / 2, 2.0)
    assert top["yoke_x"] == pytest.approx(60)
    assert top["v"] == pytest.approx(0.0, abs=1e-9)
    assert top["a"] == pytest.approx(-60 * 4.0)
    frame, _ = _at("elliptical-trammel", 35)
    assert frame.valid
    # x²/a² + y²/b² = 1 for the catalog semi-axes 140 and 90.
    assert (frame.x_mm / 140) ** 2 + (frame.y_mm / 90) ** 2 == pytest.approx(1.0, abs=1e-9)
    centre = oldham(25, 100, math.radians(40), 1.5)["centre"]
    assert math.hypot(centre[0] - 12.5, centre[1] - 0.0) == pytest.approx(12.5, abs=1e-6)


def test_exact_straight_lines_and_pantograph():
    cell = peaucellier(220, 70, 120, 120, math.radians(15), 1.0)
    assert cell["product"] == pytest.approx(cell["constant"], rel=1e-9)
    assert cell["tracer"][0] == pytest.approx((220 ** 2 - 70 ** 2) / (2 * 120), abs=1e-6)
    other = peaucellier(220, 70, 120, 120, math.radians(-20), 1.0)
    assert other["tracer"][0] == pytest.approx(cell["tracer"][0], abs=1e-6)
    scott = scott_russell(150, 150, math.radians(30), 1.0)
    assert scott["tracer"][0] == pytest.approx(0.0, abs=1e-6)
    bent = scott_russell(150, 120, math.radians(30), 1.0)
    assert abs(bent["tracer"][0]) > 1.0
    frame, _ = _at("pantograph", 25)
    assert frame.scalars[0].value == pytest.approx(2.0)


def test_traced_point_velocity_is_not_the_crank_pin():
    from mechanismlab.kinematics.fourbar import analyse_four_bar, body_point_velocity

    for code in ("grasshopper", "roberts"):
        frame, params = _at(code, 40)
        solved = analyse_four_bar(
            float(params["crank_mm"]),
            float(params["coupler_mm"]),
            float(params["output_mm"]),
            float(params["fixed_mm"]),
            math.radians(40),
            2.0,
        )
        expected = body_point_velocity(solved, frame.x_mm, frame.y_mm)
        assert expected is not None
        assert frame.vx_mm_s == pytest.approx(expected[0], rel=1e-6, abs=1e-6)
        assert frame.vy_mm_s == pytest.approx(expected[1], rel=1e-6, abs=1e-6)
        step = 1e-5
        ahead, _params = _at(code, 40 + math.degrees(step))
        behind, _params = _at(code, 40 - math.degrees(step))
        numeric_x = (ahead.x_mm - behind.x_mm) / (2 * step)
        numeric_y = (ahead.y_mm - behind.y_mm) / (2 * step)
        assert frame.vx_mm_s == pytest.approx(numeric_x * 2.0, rel=1e-2, abs=0.5)
        assert frame.vy_mm_s == pytest.approx(numeric_y * 2.0, rel=1e-2, abs=0.5)


def test_steering_is_a_left_turn_with_the_larger_angle_inside():
    frame, _params = _at("ackermann-steering", 0)
    outer = next(item.value for item in frame.scalars if item.key == "theta_o")
    inner = next(item.value for item in frame.scalars if item.key == "phi")
    assert inner > outer
    wheels = [link for link in frame.links if link.name in {"Inner wheel φ", "Outer wheel θ"}]
    assert len(wheels) == 2
    for link in wheels:
        mid_x = (link.x1 + link.x2) / 2
        # The tyre centre sits on its king pin, and the forward end is to the left of that centre.
        forward_x = link.x2 if link.y2 > link.y1 else link.x1
        assert forward_x < mid_x


def test_whitworth_time_ratio_is_not_the_slotted_lever_formula():
    from mechanismlab.kinematics.machines import whitworth_time_ratio

    ratio, return_deg, forward_deg = whitworth_time_ratio(80, 40, 220)
    assert return_deg + forward_deg == pytest.approx(360, abs=0.05)
    assert ratio == pytest.approx(forward_deg / return_deg)
    assert ratio > 1
    assert ratio == pytest.approx(1.264, abs=0.02)


def test_coriolis_and_hooke_and_steering():
    block = coriolis(0.0, 3.0, 150.0, 100.0)
    assert block["a_cor"][0] == pytest.approx(0.0, abs=1e-9)
    assert block["a_cor"][1] == pytest.approx(600.0)
    assert block["magnitude"] == pytest.approx(600.0)
    alpha = math.radians(25)
    assert hooke_ratio(0.0, alpha) == pytest.approx(math.cos(alpha))
    assert hooke_ratio(math.pi / 2, alpha) == pytest.approx(1.0 / math.cos(alpha))
    output, ratio = double_hooke(0.7, alpha, alpha, math.pi / 2)
    assert output == pytest.approx(0.7, abs=1e-9)
    assert ratio == pytest.approx(1.0, abs=1e-9)
    inner = ideal_inner_angle(15, 2400, 1400)
    assert inner > 15
    cot_gap = 1 / math.tan(math.radians(15)) - 1 / math.tan(math.radians(inner))
    assert cot_gap == pytest.approx(1400 / 2400, rel=1e-9)
    linkage = ackermann_inner(15, 2400, 1400, 280)
    assert abs(linkage - inner) < 5.0
    assert abs(linkage - inner) > 0.2


def _dot(a, b) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def test_hart_and_peaucellier_keep_playing_past_the_pole():
    hart_model = model_for("hart", {row["key"]: row["value"] for row in next(item for item in MECHANISMS if item["code"] == "hart")["params"]})
    xs = []
    previous = None
    for step in range(50):
        frame = hart_model.evaluate(step * 0.05, 110.0, 2.0, 1)
        assert frame.valid
        xs.append(frame.x_mm)
        if previous is not None:
            assert abs(frame.theta_rad - previous) < 0.2
        previous = frame.theta_rad
    assert max(xs) - min(xs) < 0.05
    blocked, _params = _at("hart", 180)
    assert blocked.valid
    assert blocked.x_mm == pytest.approx(xs[0], abs=0.05)

    straight, _params = _at("peaucellier", 25)
    through_pole, _params = _at("peaucellier", 180)
    assert straight.valid and through_pole.valid
    assert through_pole.x_mm == pytest.approx(straight.x_mm, abs=0.05)


def test_hooke_spider_is_a_cross_and_the_couplings_are_solids():
    from mechanismlab.models.spatial import hooke_model

    for degrees in (0, 25, 70, 140):
        _wires, _pivots, faces, pin, arm = hooke_model(math.radians(30), math.radians(degrees), False)
        assert _dot(pin, arm) == pytest.approx(0.0, abs=1e-8)
        assert _dot(pin, (1.0, 0.0, 0.0)) == pytest.approx(0.0, abs=1e-8)
        assert len(faces) > 20
    single, _params = _at("hooke-single", 40)
    universal, _params = _at("universal-coupling", 40)
    paired, _params = _at("hooke-double", 55)
    coupling, coupling_params = _at("oldham-coupling", 35)
    assert all(frame.valid and len(frame.solids) > 20 for frame in (single, universal, paired, coupling))
    assert any(point[2] != 0 for face in single.solids for point in face.points)
    ratio = next(item for item in paired.scalars if item.key == "ratio")
    assert ratio.value == pytest.approx(1.0, abs=1e-6)
    centre = oldham(coupling_params["offset_mm"], coupling_params["disc_mm"], math.radians(35), 2.0)["centre"]
    assert coupling.x_mm == pytest.approx(centre[0])
    assert coupling.y_mm == pytest.approx(centre[1])
    import os

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    from mechanismlab.gui.widgets.mechanism_view import MechanismView

    app = QApplication.instance() or QApplication([])
    view = MechanismView()
    hart_frame, _params = _at("hart", 110)
    cell_frame, _params = _at("peaucellier", 25)
    for frame in (single, universal, paired, coupling, hart_frame, cell_frame):
        view.render_frame(frame)
        app.processEvents()
        assert len(view.scene.items()) > 8
