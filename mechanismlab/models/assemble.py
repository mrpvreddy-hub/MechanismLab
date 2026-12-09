"""Turn a syllabus code and a parameter dictionary into one drawn frame."""

from __future__ import annotations

import math

from mechanismlab.core.exceptions import ConfigurationError
from mechanismlab.geometry.circles import circle_intersections
from mechanismlab.kinematics.analysis import (
    ackermann_arm_angle,
    steering_arm,
    coriolis,
    double_hooke,
    hooke_angle,
    hooke_ratio,
    ideal_inner_angle,
    turning_radius,
)
from mechanismlab.kinematics.fourbar import (
    analyse_four_bar,
    body_point_velocity,
    coupler_point,
    coupler_point_velocity,
    instantaneous_centres,
)
from mechanismlab.kinematics.frames import FrameState, Pivot, ScalarReadout, Segment, VectorMark
from mechanismlab.kinematics.machines import (
    elliptical_trammel,
    oldham,
    oscillating_cylinder,
    rotary_engine,
    scotch_yoke,
    slotted_lever,
    whitworth,
)
from mechanismlab.kinematics.slider_crank import analyse_slider_crank, klein_construction
from mechanismlab.kinematics.straight import hart, pantograph, peaucellier, scott_russell
from mechanismlab.kinematics.travel import assembly_arcs, rocking_crank
from mechanismlab.models.concepts import concept_frame
from mechanismlab.models.spatial import double_hooke_model, hooke_model, oldham_model


def _failed(time, theta, omega, alpha, message: str) -> FrameState:
    x = 36.0 * math.cos(theta)
    y = 36.0 * math.sin(theta)
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha,
        message=message, presentation="model", valid=False,
        links=[Segment("Input", 0, 0, x, y, "input")],
        pivots=[Pivot("O", 0, 0, True)],
    )


def _wrap(builder, time, theta, omega, alpha):
    try:
        return builder()
    except ConfigurationError as exc:
        return _failed(time, theta, omega, alpha, str(exc))


def _readout(key, label, value, unit, digits=3):
    return ScalarReadout(key, label, value, unit, digits)


def _point_velocity(result):
    if result.omega2 is None:
        return None
    return -result.omega2 * result.ay, result.omega2 * result.ax


def _output_velocity(result):
    if result.omega4 is None:
        return None
    rx, ry = result.bx - 0.0, result.by  # origin of this vector is O4, applied below
    return -result.omega4 * result.by, result.omega4 * (result.bx)  # placeholder replaced by caller


def frame_for(code: str, params: dict, time: float, theta: float, omega: float, alpha: float) -> FrameState | None:
    drawn = concept_frame(code, time, theta, omega, alpha, params)
    if drawn is not None:
        return drawn
    if code in _FOUR_BAR:
        return _wrap(lambda: _four_bar(code, params, time, theta, omega, alpha), time, theta, omega, alpha)
    if code in {"pendulum-pump", "slider-crank-analysis", "kleins-construction"}:
        return _wrap(lambda: _slider(code, params, time, theta, omega, alpha), time, theta, omega, alpha)
    builders = {
        "oscillating-cylinder": _oscillating,
        "rotary-ic-engine": _rotary,
        "crank-slotted-lever": _slotted,
        "whitworth-qrm": _whitworth,
        "elliptical-trammel": _trammel,
        "scotch-yoke": _scotch,
        "oldham-coupling": _oldham,
        "peaucellier": _peaucellier,
        "hart": _hart,
        "scott-russell": _scott,
        "pantograph": _pantograph,
        "coriolis": _coriolis,
        "hooke-single": _hooke_single,
        "hooke-double": _hooke_double,
        "universal-coupling": _universal,
        "davis-steering": _davis,
        "ackermann-steering": _ackermann,
        "correct-steering": _correct_steering,
        "mechanism-and-machine": _demo_four_bar,
        "kinematic-chain": _demo_four_bar,
        "inversion-principle": _demo_four_bar,
    }
    builder = builders.get(code)
    if builder is None:
        from mechanismlab.models.machinery import machinery_frame

        return _wrap(lambda: machinery_frame(code, params, time, theta, omega, alpha), time, theta, omega, alpha)
    return _wrap(lambda: builder(params, time, theta, omega, alpha), time, theta, omega, alpha)


_FOUR_BAR = {
    "beam-engine",
    "locomotive-coupling-rod",
    "watt-indicator",
    "grasshopper",
    "watt-straight-line",
    "tchebicheff",
    "roberts",
    "relative-velocity",
    "graphical-velocity",
    "acceleration-diagram",
    "four-bar-analysis",
    "instantaneous-centres",
}


def _four_bar(code, params, time, theta, omega, alpha) -> FrameState:
    a = float(params["crank_mm"])
    b = float(params["coupler_mm"])
    c = float(params["output_mm"])
    d = float(params["fixed_mm"])
    solved = analyse_four_bar(a, b, c, d, theta, omega)
    fraction = 0.5 if code in {"watt-straight-line", "tchebicheff", "watt-indicator"} else 0.0
    if code == "grasshopper":
        direction = math.hypot(solved.bx - solved.ax, solved.by - solved.ay) or 1.0
        extra = 0.45 * b
        tx = solved.bx + extra * (solved.bx - solved.ax) / direction
        ty = solved.by + extra * (solved.by - solved.ay) / direction
    elif code == "roberts":
        left, right = circle_intersections(solved.ax, solved.ay, b, solved.bx, solved.by, b)
        # The equilateral point farther from the frame.
        tx, ty = max((left, right), key=lambda p: p[1])
    else:
        tx, ty = coupler_point(solved, fraction if fraction else 1.0)
        if fraction == 0.0:
            tx, ty = solved.bx, solved.by
    links = [
        Segment("Frame", 0, 0, d, 0, "ground"),
        Segment("Crank", 0, 0, solved.ax, solved.ay, "input"),
        Segment("Coupler", solved.ax, solved.ay, solved.bx, solved.by, "coupler"),
        Segment("Output", d, 0, solved.bx, solved.by, "output"),
    ]
    if code == "grasshopper":
        links.append(Segment("Tracer arm", solved.bx, solved.by, tx, ty, "output"))
    if code == "roberts":
        links.append(Segment("Tracer", solved.ax, solved.ay, tx, ty, "output"))
        links.append(Segment("Tracer", solved.bx, solved.by, tx, ty, "output"))
    pivots = [
        Pivot("O2", 0, 0, True), Pivot("O4", d, 0, True),
        Pivot("A", solved.ax, solved.ay, False), Pivot("B", solved.bx, solved.by, False),
    ]
    vectors = []
    va = _point_velocity(solved)
    if va is not None:
        vectors.append(VectorMark("vA", solved.ax, solved.ay, va[0], va[1], "velocity"))
        vectors.append(VectorMark("aA", solved.ax, solved.ay, -omega * omega * solved.ax, -omega * omega * solved.ay, "acceleration"))
    if solved.omega4 is not None:
        rx, ry = solved.bx - d, solved.by
        vectors.append(VectorMark("vB", solved.bx, solved.by, -solved.omega4 * ry, solved.omega4 * rx, "velocity"))
        if solved.alpha4 is not None:
            ax_b = -solved.alpha4 * ry - solved.omega4 * solved.omega4 * rx
            ay_b = solved.alpha4 * rx - solved.omega4 * solved.omega4 * ry
            vectors.append(VectorMark("aB", solved.bx, solved.by, ax_b, ay_b, "acceleration"))
    scalars = [
        _readout("mu", "Transmission angle", solved.transmission_deg, "deg", 2),
        _readout("theta3", "Coupler angle", math.degrees(solved.theta3), "deg", 2),
        _readout("theta4", "Output angle", math.degrees(solved.theta4), "deg", 2),
    ]
    if solved.omega3 is not None and solved.omega4 is not None:
        scalars.append(_readout("omega3", "Coupler angular velocity", solved.omega3, "rad/s", 4))
        scalars.append(_readout("omega4", "Output angular velocity", solved.omega4, "rad/s", 4))
        if abs(solved.omega4) > 1e-6:
            scalars.append(_readout("ma", "Angular mechanical advantage", solved.omega2 / solved.omega4, "", 3))
    if solved.alpha3 is not None and solved.alpha4 is not None:
        scalars.append(_readout("alpha3", "Coupler angular acceleration", solved.alpha3, "rad/s²", 4))
        scalars.append(_readout("alpha4", "Output angular acceleration", solved.alpha4, "rad/s²", 4))
    i13 = i24 = None
    if code in {"instantaneous-centres", "centroids-axodes", "four-bar-analysis"}:
        i13, i24 = instantaneous_centres(solved, d)
        if i13 is not None:
            pivots.append(Pivot("I13", i13[0], i13[1], False))
        if i24 is not None:
            pivots.append(Pivot("I24", i24[0], i24[1], False))
        if i13 is not None and i24 is not None and solved.omega4 not in (None, 0):
            d12 = math.hypot(i24[0], i24[1])
            d14 = math.hypot(i24[0] - d, i24[1])
            if d12 > 1e-6:
                scalars.append(_readout("ic_ratio", "ω2/ω4 from centres", d14 / d12, "", 4))
    trace = (tx, ty)
    if code == "centroids-axodes" and i13 is not None:
        trace = i13
        tx, ty = i13
    vx = vy = None
    if code in {"roberts", "grasshopper"}:
        point_velocity = body_point_velocity(solved, tx, ty)
        if point_velocity is not None:
            vx, vy = point_velocity
    elif code != "centroids-axodes" and fraction in {0.0, 1.0} and solved.omega4 is not None:
        rx, ry = solved.bx - d, solved.by
        vx, vy = -solved.omega4 * ry, solved.omega4 * rx
    elif code != "centroids-axodes":
        point_velocity = coupler_point_velocity(solved, 0.0 if fraction == 0 else fraction)
        if point_velocity is not None:
            vx, vy = point_velocity
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha,
        message=solved.message, presentation="model", links=links, pivots=pivots,
        vectors=vectors, scalars=scalars, trace_x_mm=trace[0], trace_y_mm=trace[1],
        x_mm=tx, y_mm=ty, vx_mm_s=vx, vy_mm_s=vy,
        speed_mm_s=None if vx is None or vy is None else math.hypot(vx, vy),
        valid=True,
    )


def _demo_four_bar(params, time, theta, omega, alpha) -> FrameState:
    demo = {"crank_mm": 60, "coupler_mm": 160, "output_mm": 140, "fixed_mm": 180}
    return _four_bar("beam-engine", demo, time, theta, omega, alpha)


def _slider(code, params, time, theta, omega, alpha) -> FrameState:
    solved = analyse_slider_crank(float(params["crank_mm"]), float(params["rod_mm"]), theta, omega)
    links = [
        Segment("Crank", 0, 0, solved.pin_x, solved.pin_y, "input"),
        Segment("Connecting rod", solved.pin_x, solved.pin_y, solved.slider_x, 0, "coupler"),
        Segment("Guide", -20, 0, float(params["crank_mm"]) + float(params["rod_mm"]) + 30, 0, "ground"),
    ]
    if code == "kleins-construction":
        figure = klein_construction(solved)
        links.append(Segment("Velocity image", 0, 0, figure.foot[0], figure.foot[1], "coupler"))
        links.append(Segment("Rod to foot", solved.pin_x, solved.pin_y, figure.foot[0], figure.foot[1], "coupler"))
        if figure.stroke_point is not None and figure.left is not None and figure.right is not None:
            radius = math.hypot(solved.pin_x - figure.foot[0], solved.pin_y - figure.foot[1])
            links.extend(_ring(solved.pin_x, solved.pin_y, radius, "Acceleration circle", "output"))
            mid_x = (solved.pin_x + solved.slider_x) / 2.0
            mid_y = solved.pin_y / 2.0
            links.extend(_ring(mid_x, mid_y, float(params["rod_mm"]) / 2.0, "Rod circle", "coupler"))
            links.append(Segment(
                "Common chord", figure.left[0], figure.left[1], figure.stroke_point[0], figure.stroke_point[1], "output",
            ))
            links.append(Segment("a/ω²", 0, 0, figure.stroke_point[0], 0, "output"))
        elif abs(omega) > 1e-6:
            image = -solved.slider_a / (omega * omega)
            links.append(Segment("a/ω²", 0, 0, image, 0, "output"))
    vectors = [
        VectorMark("vB", solved.slider_x, 0, solved.slider_v, 0, "velocity"),
        VectorMark("aB", solved.slider_x, 0, solved.slider_a, 0, "acceleration"),
    ]
    scalars = [
        _readout("s", "Slider position", solved.slider_x, "mm"),
        _readout("vs", "Slider velocity", solved.slider_v, "mm/s"),
        _readout("as", "Slider acceleration", solved.slider_a, "mm/s²"),
        _readout("phi", "Rod angle", math.degrees(solved.phi), "deg", 2),
        _readout("omega_rod", "Rod angular velocity", solved.omega_rod, "rad/s", 4),
        _readout("alpha_rod", "Rod angular acceleration", solved.alpha_rod, "rad/s²", 4),
    ]
    note = solved.message
    if code == "kleins-construction":
        figure = klein_construction(solved)
        if figure.stroke_point is None:
            note += " At this angle the acceleration circles collapse, so the length a/ω² is taken from the analytical acceleration."
        else:
            note += " Klein's chord meets the line of stroke at N. The piston acceleration is −ω² times ON."
            scalars.append(_readout("ON", "Klein length ON", figure.stroke_point[0], "mm", 3))
    if code == "pendulum-pump":
        note += " The connecting rod's oscillation is the pendulum motion of this inversion."
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=note,
        presentation="model", links=links,
        pivots=[Pivot("O", 0, 0, True), Pivot("A", solved.pin_x, solved.pin_y, False), Pivot("B", solved.slider_x, 0, False)],
        vectors=vectors, scalars=scalars, trace_x_mm=solved.slider_x, trace_y_mm=0.0,
        x_mm=solved.slider_x, y_mm=0.0, vx_mm_s=solved.slider_v, vy_mm_s=0.0,
        ax_mm_s2=solved.slider_a, ay_mm_s2=0.0, speed_mm_s=abs(solved.slider_v), accel_mm_s2=abs(solved.slider_a),
    )


def _oscillating(params, time, theta, omega, alpha) -> FrameState:
    solved = oscillating_cylinder(
        float(params["crank_mm"]), float(params["trunnion_mm"]), float(params["rod_mm"]), theta, omega
    )
    pin = solved["pin"]
    tr = float(params["trunnion_mm"])
    barrel = float(params["rod_mm"])
    angle = solved["angle"]
    end = (tr + barrel * math.cos(angle), barrel * math.sin(angle))
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=solved["message"],
        presentation="model",
        links=[
            Segment("Crank", 0, 0, pin[0], pin[1], "input"),
            Segment("Cylinder", tr, 0, end[0], end[1], "output"),
        ],
        pivots=[Pivot("O", 0, 0, True), Pivot("Trunnion", tr, 0, True), Pivot("Pin", pin[0], pin[1], False)],
        scalars=[
            _readout("s", "Pin distance from trunnion", solved["distance"], "mm"),
            _readout("psi", "Cylinder angle", math.degrees(angle), "deg", 2),
            _readout("omega_c", "Cylinder angular velocity", solved["omega"], "rad/s", 4),
            _readout("vs", "Radial sliding velocity", solved["radial_v"], "mm/s"),
        ],
        trace_x_mm=pin[0], trace_y_mm=pin[1], x_mm=solved["distance"], y_mm=0.0,
        vx_mm_s=solved["radial_v"], vy_mm_s=0.0, speed_mm_s=abs(solved["radial_v"]),
        valid=solved["inside"],
    )


def _rotary(params, time, theta, omega, alpha) -> FrameState:
    solved = rotary_engine(
        float(params["crank_mm"]), float(params["rod_mm"]), int(params["cylinders"]), theta, omega
    )
    links = []
    pivots = [Pivot("Shaft", 0, 0, True), Pivot("Crank pin", float(params["crank_mm"]), 0, True)]
    first = solved["pistons"][0]
    for index, piston in enumerate(solved["pistons"]):
        links.append(Segment(f"Cylinder {index + 1}", 0, 0, piston[0], piston[1], "output" if index else "input"))
        pivots.append(Pivot(f"P{index + 1}", piston[0], piston[1], False))
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=solved["message"],
        presentation="model", links=links, pivots=pivots,
        scalars=[
            _readout("s", "Piston radius, cylinder 1", first[2], "mm"),
            _readout("vs", "Radial velocity, cylinder 1", solved["slider_v"], "mm/s"),
            _readout("as", "Radial acceleration, cylinder 1", solved["slider_a"], "mm/s²"),
        ],
        trace_x_mm=first[0], trace_y_mm=first[1], x_mm=first[2], y_mm=0.0,
        vx_mm_s=solved["slider_v"], vy_mm_s=0.0, ax_mm_s2=solved["slider_a"], ay_mm_s2=0.0,
        speed_mm_s=abs(solved["slider_v"]), accel_mm_s2=abs(solved["slider_a"]),
    )


def _slotted(params, time, theta, omega, alpha) -> FrameState:
    solved = slotted_lever(
        float(params["crank_mm"]), float(params["centre_mm"]), float(params["lever_mm"]), theta, omega
    )
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=solved.message,
        presentation="model",
        links=[
            Segment("Crank", 0, 0, solved.pin_x, solved.pin_y, "input"),
            Segment("Slotted lever", float(params["centre_mm"]), 0, solved.tip_x, solved.tip_y, "output"),
        ],
        pivots=[
            Pivot("O", 0, 0, True), Pivot("C", float(params["centre_mm"]), 0, True),
            Pivot("Block", solved.pin_x, solved.pin_y, False), Pivot("Tip", solved.tip_x, solved.tip_y, False),
        ],
        scalars=[
            _readout("psi", "Lever angle", math.degrees(solved.angle), "deg", 2),
            _readout("omega_l", "Lever angular velocity", solved.omega, "rad/s", 4),
        ],
        trace_x_mm=solved.tip_x, trace_y_mm=solved.tip_y, x_mm=solved.tip_x, y_mm=solved.tip_y,
        speed_mm_s=abs(solved.omega) * float(params["lever_mm"]),
    )


def _whitworth(params, time, theta, omega, alpha) -> FrameState:
    solved = whitworth(float(params["crank_mm"]), float(params["centre_mm"]), float(params["rod_mm"]), theta, omega)
    centre = float(params["centre_mm"])
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=solved.message,
        presentation="model",
        links=[
            Segment("Driving crank", 0, 0, solved.pin_x, solved.pin_y, "input"),
            Segment("Slotted arm", centre, 0, solved.arm_x, solved.arm_y, "coupler"),
            Segment("Connecting rod", solved.arm_x, solved.arm_y, solved.ram_x, centre, "output"),
            Segment("Ram guide", centre - 20, centre, solved.ram_x + 40, centre, "ground"),
        ],
        pivots=[
            Pivot("O", 0, 0, True), Pivot("C", centre, 0, True),
            Pivot("Pin", solved.pin_x, solved.pin_y, False), Pivot("Ram", solved.ram_x, centre, False),
        ],
        vectors=[VectorMark("vR", solved.ram_x, centre, solved.ram_v, 0, "velocity")],
        scalars=[
            _readout("s", "Ram position", solved.ram_x, "mm"),
            _readout("vs", "Ram velocity", solved.ram_v, "mm/s"),
            _readout("as", "Ram acceleration", solved.ram_a, "mm/s²"),
            _readout("omega_a", "Arm angular velocity", solved.arm_omega, "rad/s", 4),
        ],
        trace_x_mm=solved.ram_x, trace_y_mm=centre, x_mm=solved.ram_x, y_mm=centre,
        vx_mm_s=solved.ram_v, vy_mm_s=0.0, ax_mm_s2=solved.ram_a, ay_mm_s2=0.0,
        speed_mm_s=abs(solved.ram_v), accel_mm_s2=abs(solved.ram_a),
    )


def _trammel(params, time, theta, omega, alpha) -> FrameState:
    solved = elliptical_trammel(float(params["semi_a_mm"]), float(params["semi_b_mm"]), theta, omega)
    sx, sy = solved["slider_x"], solved["slider_y"]
    tracer = solved["tracer"]
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=solved["message"],
        presentation="model",
        links=[
            Segment("X guide", -max(sx[0], 20) - 10, 0, max(sx[0], 20) + 10, 0, "ground"),
            Segment("Y guide", 0, -10, 0, max(sy[1], 20) + 10, "ground"),
            Segment("Bar", sx[0], sx[1], sy[0], sy[1], "coupler"),
        ],
        pivots=[Pivot("X slider", sx[0], 0, False), Pivot("Y slider", 0, sy[1], False), Pivot("Tracer", tracer[0], tracer[1], False)],
        vectors=[VectorMark("v", tracer[0], tracer[1], solved["v"][0], solved["v"][1], "velocity"),
                 VectorMark("a", tracer[0], tracer[1], solved["a"][0], solved["a"][1], "acceleration")],
        scalars=[_readout("x", "Tracer x", tracer[0], "mm"), _readout("y", "Tracer y", tracer[1], "mm")],
        trace_x_mm=tracer[0], trace_y_mm=tracer[1], x_mm=tracer[0], y_mm=tracer[1],
        vx_mm_s=solved["v"][0], vy_mm_s=solved["v"][1], ax_mm_s2=solved["a"][0], ay_mm_s2=solved["a"][1],
        speed_mm_s=math.hypot(*solved["v"]), accel_mm_s2=math.hypot(*solved["a"]),
    )


def _scotch(params, time, theta, omega, alpha) -> FrameState:
    solved = scotch_yoke(float(params["crank_mm"]), theta, omega)
    pin = solved["pin"]
    x = solved["yoke_x"]
    radius = float(params["crank_mm"])
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=solved["message"],
        presentation="model",
        links=[
            Segment("Crank", 0, 0, pin[0], pin[1], "input"),
            Segment("Slot", x - 16, -radius - 20, x + 16, radius + 20, "coupler"),
            Segment("Yoke", x, -radius - 30, x + 70, -radius - 30, "output"),
            Segment("Guide", -10, -radius - 30, radius + 90, -radius - 30, "ground"),
        ],
        pivots=[Pivot("O", 0, 0, True), Pivot("Pin", pin[0], pin[1], False), Pivot("Yoke", x, -radius - 30, False)],
        vectors=[VectorMark("v", x, -radius - 30, solved["v"], 0, "velocity"), VectorMark("a", x, -radius - 30, solved["a"], 0, "acceleration")],
        scalars=[
            _readout("x", "Yoke displacement", x, "mm"),
            _readout("v", "Yoke velocity", solved["v"], "mm/s"),
            _readout("a", "Yoke acceleration", solved["a"], "mm/s²"),
        ],
        trace_x_mm=x, trace_y_mm=-radius - 30, x_mm=x, y_mm=0.0,
        vx_mm_s=solved["v"], vy_mm_s=0.0, ax_mm_s2=solved["a"], ay_mm_s2=0.0,
        speed_mm_s=abs(solved["v"]), accel_mm_s2=abs(solved["a"]),
    )


def _oldham(params, time, theta, omega, alpha) -> FrameState:
    solved = oldham(float(params["offset_mm"]), float(params["disc_mm"]), theta, omega)
    centre = solved["centre"]
    offset = float(params["offset_mm"])
    wires, pivots, faces = oldham_model(offset, float(params["disc_mm"]), theta, centre)
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha,
        message=(
            "Oldham coupling. The two tongues on the floating disc are at 90°. "
            "Both shafts turn through the same angle, and the disc centre orbits between them."
        ),
        presentation="model",
        links=wires,
        pivots=pivots,
        solids=faces,
        draw_theta=False,
        vectors=[VectorMark("v", centre[0], centre[1], solved["v"][0], solved["v"][1], "velocity")],
        scalars=[
            _readout("phi", "Output shaft angle", math.degrees(solved["output_angle"]), "deg", 2),
            _readout("ratio", "Speed ratio", 1.0, "", 2),
        ],
        trace_x_mm=centre[0], trace_y_mm=centre[1], x_mm=centre[0], y_mm=centre[1],
        vx_mm_s=solved["v"][0], vy_mm_s=solved["v"][1], speed_mm_s=math.hypot(*solved["v"]),
    )


def _theta0(params, theta: float) -> float:
    if "theta0_deg" in params:
        return math.radians(float(params["theta0_deg"]))
    return theta


_ARC_CACHE: dict[tuple, tuple] = {}


def _rock(params, theta: float, omega: float, key: tuple, probe):
    arcs = _ARC_CACHE.get(key)
    if arcs is None:
        arcs = assembly_arcs(probe)
        _ARC_CACHE[key] = arcs
    return rocking_crank(theta, omega, _theta0(params, theta), arcs)


def _peaucellier(params, time, theta, omega, alpha) -> FrameState:
    long = float(params["long_mm"])
    side = float(params["rhombus_mm"])
    crank = float(params["crank_mm"])
    fixed = float(params["fixed_mm"])
    angle, crank_omega, note = _rock(
        params,
        theta,
        omega,
        ("peaucellier", round(long, 3), round(side, 3), round(crank, 3), round(fixed, 3)),
        lambda sample: peaucellier(long, side, crank, fixed, sample, 0.0),
    )
    solved = peaucellier(long, side, crank, fixed, angle, crank_omega)
    driven, tracer = solved["driven"], solved["tracer"]
    left, right = solved["side"]
    raised = 28.0
    return FrameState(
        time_s=time, theta_rad=angle, omega_rad_s=crank_omega, alpha_rad_s2=alpha,
        message=(note + " " if note else "") + solved["message"],
        presentation="model",
        theta_at=(fixed, 0.0),
        links=[
            Segment("Long", 0, 0, left[0], left[1], "input", 0.0, raised),
            Segment("Long", 0, 0, right[0], right[1], "input", 0.0, raised),
            Segment("Rhombus", left[0], left[1], driven[0], driven[1], "coupler", raised, 0.0),
            Segment("Rhombus", right[0], right[1], driven[0], driven[1], "coupler", raised, 0.0),
            Segment("Rhombus", left[0], left[1], tracer[0], tracer[1], "output", raised, 0.0),
            Segment("Rhombus", right[0], right[1], tracer[0], tracer[1], "output", raised, 0.0),
            Segment("Crank", fixed, 0, driven[0], driven[1], "input"),
        ],
        pivots=[
            Pivot("Pole", 0, 0, True),
            Pivot("Crank pivot", fixed, 0, True),
            Pivot("Left", left[0], left[1], False, raised),
            Pivot("Right", right[0], right[1], False, raised),
            Pivot("Tracer", tracer[0], tracer[1], False),
        ],
        scalars=[
            _readout("product", "OB · OT", solved["product"], "mm²", 1),
            _readout("k", "L² − s²", solved["constant"], "mm²", 1),
            _readout("x", "Tracer x", tracer[0], "mm"),
        ],
        trace_x_mm=tracer[0], trace_y_mm=tracer[1], x_mm=tracer[0], y_mm=tracer[1],
        vx_mm_s=solved["v"][0], vy_mm_s=solved["v"][1], speed_mm_s=math.hypot(*solved["v"]),
    )


def _ring(cx: float, cy: float, radius: float, name: str, role: str, count: int = 36) -> list[Segment]:
    points = [
        (cx + radius * math.cos(2 * math.pi * index / count), cy + radius * math.sin(2 * math.pi * index / count))
        for index in range(count + 1)
    ]
    return [
        Segment(name, x1, y1, x2, y2, role)
        for (x1, y1), (x2, y2) in zip(points, points[1:])
    ]


def _hart(params, time, theta, omega, alpha) -> FrameState:
    long = float(params["long_mm"])
    short = float(params["short_mm"])
    angle, crank_omega, note = _rock(
        params, theta, omega, ("hart", round(long, 3), round(short, 3)), lambda sample: hart(long, short, sample, 0.0)
    )
    solved = hart(long, short, angle, crank_omega)
    joint_a, joint_b = solved["A"], solved["B"]
    joint_c, joint_d = solved["C"], solved["D"]
    pin, tracer, pivot = solved["pin"], solved["tracer"], solved["pivot"]
    raised = 36.0
    line = solved["line_x"]
    return FrameState(
        time_s=time, theta_rad=angle, omega_rad_s=crank_omega, alpha_rad_s2=alpha,
        message=note + " The crossed bars carry the tracer along the vertical rail.",
        presentation="model",
        theta_at=pivot,
        links=[
            Segment("Crank", pivot[0], pivot[1], pin[0], pin[1], "input"),
            Segment("Long AB", joint_a[0], joint_a[1], joint_b[0], joint_b[1], "coupler"),
            Segment("Short BC", joint_b[0], joint_b[1], joint_c[0], joint_c[1], "output", 0.0, raised),
            Segment("Long CD", joint_c[0], joint_c[1], joint_d[0], joint_d[1], "coupler", raised, raised),
            Segment("Short DA", joint_d[0], joint_d[1], joint_a[0], joint_a[1], "output", raised, 0.0),
            Segment("Rail", line - 7, -160, line - 7, 160, "ground", raised, raised),
            Segment("Rail", line + 7, -160, line + 7, 160, "ground", raised, raised),
            Segment("Tracer shoe", tracer[0], tracer[1] - 14, tracer[0], tracer[1] + 14, "output", raised, raised),
        ],
        pivots=[
            Pivot("Crank", pivot[0], pivot[1], True),
            Pivot("Pole", 0, 0, True),
            Pivot("A", joint_a[0], joint_a[1], False),
            Pivot("B", joint_b[0], joint_b[1], False),
            Pivot("C", joint_c[0], joint_c[1], False, raised),
            Pivot("D", joint_d[0], joint_d[1], False, raised),
            Pivot("Tracer", tracer[0], tracer[1], False, raised),
        ],
        scalars=[
            _readout("x", "Tracer x", tracer[0], "mm"),
            _readout("y", "Tracer y", tracer[1], "mm"),
            _readout("line", "Line x", solved["line_x"], "mm", 2),
        ],
        trace_x_mm=tracer[0], trace_y_mm=tracer[1], x_mm=tracer[0], y_mm=tracer[1],
        vx_mm_s=solved["v"][0], vy_mm_s=solved["v"][1], speed_mm_s=abs(solved["v"][1]),
    )


def _scott(params, time, theta, omega, alpha) -> FrameState:
    solved = scott_russell(float(params["link_a_mm"]), float(params["link_b_mm"]), theta, omega)
    joint, slider, tracer = solved["joint"], solved["slider"], solved["tracer"]
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=solved["message"],
        presentation="model",
        links=[
            Segment("Guide", -2 * float(params["link_a_mm"]), 0, 2 * float(params["link_a_mm"]), 0, "ground"),
            Segment("Crank to joint", 0, 0, joint[0], joint[1], "input"),
            Segment("Bar", slider[0], slider[1], tracer[0], tracer[1], "coupler"),
        ],
        pivots=[Pivot("O", 0, 0, True), Pivot("Slider", slider[0], slider[1], False), Pivot("Tracer", tracer[0], tracer[1], False)],
        scalars=[_readout("x", "Tracer x", tracer[0], "mm"), _readout("y", "Tracer y", tracer[1], "mm")],
        trace_x_mm=tracer[0], trace_y_mm=tracer[1], x_mm=tracer[0], y_mm=tracer[1],
        vx_mm_s=solved["v"][0], vy_mm_s=solved["v"][1], speed_mm_s=math.hypot(*solved["v"]),
    )


def _pantograph(params, time, theta, omega, alpha) -> FrameState:
    solved = pantograph(float(params["input_mm"]), float(params["output_mm"]), theta, omega)
    inp, out = solved["input"], solved["output"]
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=solved["message"],
        presentation="model",
        links=[Segment("Input arm", 0, 0, inp[0], inp[1], "input"), Segment("Output arm", 0, 0, out[0], out[1], "output")],
        pivots=[Pivot("O", 0, 0, True), Pivot("Input", inp[0], inp[1], False), Pivot("Output", out[0], out[1], False)],
        scalars=[_readout("k", "Scale", solved["scale"], "", 4)],
        trace_x_mm=out[0], trace_y_mm=out[1], x_mm=out[0], y_mm=out[1],
        vx_mm_s=solved["v"][0], vy_mm_s=solved["v"][1], speed_mm_s=math.hypot(*solved["v"]),
    )


def _coriolis(params, time, theta, omega, alpha) -> FrameState:
    # The signed spin is the link's ω. The parameter omega_rad_s is the same magnitude;
    # the workspace already folded the sign into ``omega``.
    solved = coriolis(theta, omega, float(params["radius_mm"]), float(params["slide_mm_s"]))
    pos = solved["position"]
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=solved["message"],
        presentation="model",
        links=[Segment("Rotating link", 0, 0, pos[0], pos[1], "input")],
        pivots=[Pivot("O", 0, 0, True), Pivot("Block", pos[0], pos[1], False)],
        vectors=[
            VectorMark("v_rel", pos[0], pos[1], solved["v_rel"][0], solved["v_rel"][1], "velocity"),
            VectorMark("a_cor", pos[0], pos[1], solved["a_cor"][0], solved["a_cor"][1], "acceleration"),
            VectorMark("a_n", pos[0], pos[1], solved["a_cent"][0], solved["a_cent"][1], "acceleration"),
        ],
        scalars=[_readout("acor", "Coriolis magnitude", solved["magnitude"], "mm/s²")],
        x_mm=pos[0], y_mm=pos[1],
        ax_mm_s2=solved["a_cor"][0], ay_mm_s2=solved["a_cor"][1],
        accel_mm_s2=solved["magnitude"],
    )


def _hooke_frame(params, time, theta, omega, alpha, housing: bool, message: str) -> FrameState:
    shaft = math.radians(float(params["alpha_deg"]))
    phi = hooke_angle(theta, shaft)
    ratio = hooke_ratio(theta, shaft)
    wires, pivots, faces, _pin, _arm = hooke_model(shaft, theta, housing)
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha,
        message=message,
        presentation="model",
        links=wires,
        pivots=pivots,
        solids=faces,
        draw_theta=False,
        scalars=[
            _readout("phi", "Output angle", math.degrees(phi), "deg", 2),
            _readout("ratio", "ω_out / ω_in", ratio, "", 4),
            _readout("omega_out", "Output angular velocity", ratio * omega, "rad/s", 4),
        ],
        x_mm=math.degrees(phi), y_mm=0.0, vx_mm_s=ratio * omega, vy_mm_s=0.0,
    )


def _hooke_single(params, time, theta, omega, alpha) -> FrameState:
    return _hooke_frame(
        params, time, theta, omega, alpha, False,
        "Single Hooke's joint. The blue fork is the input, the cross is the spider, and the orange fork is the output. "
        "tan φ = cos α tan θ, so the output speed is not constant.",
    )


def _universal(params, time, theta, omega, alpha) -> FrameState:
    return _hooke_frame(
        params, time, theta, omega, alpha, True,
        "Universal coupling: one Hooke's joint between two flanged shafts. "
        "The output shaft speeds up and slows down twice per revolution.",
    )


def _hooke_double(params, time, theta, omega, alpha) -> FrameState:
    a1 = math.radians(float(params["alpha1_deg"]))
    a2 = math.radians(float(params["alpha2_deg"]))
    fork = math.radians(float(params["fork_deg"]))
    output, ratio = double_hooke(theta, a1, a2, fork)
    wires, pivots, faces = double_hooke_model(a1, a2, fork, theta)
    equal = abs(a1 - a2) <= math.radians(0.2) and abs(fork - math.pi / 2.0) <= math.radians(0.6)
    if equal:
        note = (
            "Double Hooke's joint. The two bends are equal and the intermediate forks are in line, "
            "so the output shaft turns at the input speed. The middle shaft still fluctuates."
        )
    else:
        note = (
            "Double Hooke's joint. The output speed is constant only when the two shaft angles are equal "
            "and the intermediate forks are in the same plane (fork phase 90°)."
        )
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha,
        message=note,
        presentation="model",
        links=wires,
        pivots=pivots,
        solids=faces,
        draw_theta=False,
        scalars=[
            _readout("phi", "Output angle", math.degrees(output), "deg", 2),
            _readout("ratio", "ω_out / ω_in", ratio, "", 4),
        ],
        x_mm=math.degrees(output), y_mm=0.0, vx_mm_s=ratio * omega, vy_mm_s=0.0,
    )


def _tyre(origin: tuple[float, float], steer_deg: float, name: str, length: float) -> Segment:
    """Wheel centre-line. Positive steer yaws both wheels counterclockwise: a left turn."""
    heading = math.radians(90.0 + steer_deg)
    half = length / 2.0
    ux, uy = math.cos(heading), math.sin(heading)
    return Segment(
        name,
        origin[0] - half * ux,
        origin[1] - half * uy,
        origin[0] + half * ux,
        origin[1] + half * uy,
        "output",
    )


def _toward(origin: tuple[float, float], target: tuple[float, float], reach: float, name: str) -> Segment:
    dx, dy = target[0] - origin[0], target[1] - origin[1]
    distance = math.hypot(dx, dy) or 1.0
    step = min(distance, reach)
    return Segment(name, origin[0], origin[1], origin[0] + dx / distance * step, origin[1] + dy / distance * step, "guide")


def _steering_frame(kind: str, params, time, theta, omega, alpha) -> FrameState:
    wheelbase = float(params["wheelbase_mm"])
    track = float(params["track_mm"])
    outer = float(params["steer_deg"])
    # A small oscillation around the chosen angle so Play shows the wheels turning.
    outer = max(1.0, min(40.0, outer + 8.0 * math.sin(theta)))
    ideal = ideal_inner_angle(outer, wheelbase, track)
    radius = turning_radius(outer, wheelbase, track)
    arm = max(80.0, track / 5.0)
    signed_inner = 0.0
    if kind == "ackermann":
        signed_inner = ackermann_arm_angle(outer, wheelbase, track, arm)
        inner = abs(signed_inner)
        note = (
            "Left turn, seen from above. Both wheels yaw the same way. "
            "Ackermann is a trapezium of turning pairs: the inner wheel turns more, "
            "but only approximately onto cot θ − cot φ = c / b."
        )
    elif kind == "davis":
        inner = ideal
        note = (
            "Left turn, seen from above. Davis uses sliding pairs, so the inner angle "
            "meets cot θ − cot φ = c / b at every position. θ is the outer (right) wheel "
            "and φ is the inner (left) wheel."
        )
    else:
        inner = ideal
        note = (
            "Left turn, seen from above. The inner wheel is the larger angle. "
            "The two wheel axes meet at one centre on the line of the rear axle when "
            "cot θ − cot φ = c / b."
        )
    half = track / 2.0
    left = (-half, wheelbase)
    right = (half, wheelbase)
    icr = (half - wheelbase / math.tan(math.radians(outer)), 0.0)
    tyre = max(160.0, 0.16 * wheelbase)
    body = 0.62 * half
    nose = 0.86 * wheelbase
    tail = 0.14 * wheelbase
    links = [
        Segment("Rear axle", -half, 0, half, 0, "ground"),
        Segment("Left side", -body, tail, -body, nose, "ground"),
        Segment("Right side", body, tail, body, nose, "ground"),
        Segment("Front of body", -body, nose, body, nose, "ground"),
        Segment("Rear of body", -body, tail, body, tail, "ground"),
        Segment("Front axle", -half, wheelbase, half, wheelbase, "input"),
        _tyre(right, outer, "Outer wheel θ", tyre),
        _tyre(left, inner, "Inner wheel φ", tyre),
        _tyre((half, 0.0), 0.0, "Rear wheel", tyre * 0.85),
        _tyre((-half, 0.0), 0.0, "Rear wheel", tyre * 0.85),
    ]
    if kind == "ackermann":
        _king_r, end_r = steering_arm(1.0, outer, wheelbase, track, arm)
        _king_l, end_l = steering_arm(-1.0, signed_inner, wheelbase, track, arm)
        links.extend(
            [
                Segment("Steering arm", right[0], right[1], end_r[0], end_r[1], "coupler"),
                Segment("Steering arm", left[0], left[1], end_l[0], end_l[1], "coupler"),
                Segment("Track rod", end_l[0], end_l[1], end_r[0], end_r[1], "coupler"),
            ]
        )
    elif kind == "davis":
        _king_r, end_r = steering_arm(1.0, outer, wheelbase, track, arm)
        _king_l, end_l = steering_arm(-1.0, inner, wheelbase, track, arm)
        slide_y = wheelbase - arm * 0.55
        slide = 0.22 * track * math.sin(math.radians(outer))
        links.extend(
            [
                Segment("Bell crank", right[0], right[1], end_r[0], end_r[1], "coupler"),
                Segment("Bell crank", left[0], left[1], end_l[0], end_l[1], "coupler"),
                Segment("Sliding pair", end_l[0], end_l[1], slide, slide_y, "input"),
                Segment("Sliding pair", slide, slide_y, end_r[0], end_r[1], "input"),
                Segment("Axle slide", -0.28 * track, slide_y, 0.28 * track, slide_y, "ground"),
            ]
        )
    reach = wheelbase * 0.92
    show_centre = abs(icr[0]) <= wheelbase * 2.4
    links.append(_toward(right, icr, reach if not show_centre else 1e9, "Outer-wheel axis"))
    links.append(_toward(left, icr, reach if not show_centre else 1e9, "Inner-wheel axis"))
    pivots = [
        Pivot("Outer king pin", right[0], right[1], True),
        Pivot("Inner king pin", left[0], left[1], True),
        Pivot("Forward", 0.0, wheelbase + tyre * 0.55, False),
    ]
    if show_centre:
        pivots.append(Pivot("Turn centre", icr[0], icr[1], False))
    error = inner - ideal
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha, message=note,
        presentation="model",
        links=links,
        pivots=pivots,
        scalars=[
            _readout("theta_o", "Outer angle θ (right wheel)", outer, "deg", 2),
            _readout("phi", "Inner angle φ (left wheel)", inner, "deg", 2),
            _readout("phi_ideal", "Correct inner angle", ideal, "deg", 2),
            _readout("error", "Inner-angle error", error, "deg", 3),
            _readout("R", "Turn radius to centreline", radius, "mm", 1),
        ],
        x_mm=inner, y_mm=outer,
    )


def _davis(params, time, theta, omega, alpha) -> FrameState:
    return _steering_frame("davis", params, time, theta, omega, alpha)


def _ackermann(params, time, theta, omega, alpha) -> FrameState:
    return _steering_frame("ackermann", params, time, theta, omega, alpha)


def _correct_steering(params, time, theta, omega, alpha) -> FrameState:
    return _steering_frame("correct", params, time, theta, omega, alpha)
