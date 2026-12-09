"""Cam and gear frames. Every coordinate comes from the kinematics modules."""

from __future__ import annotations

import math

from mechanismlab.core.exceptions import ConfigurationError
from mechanismlab.kinematics.cams import (
    flat_face_offset,
    flat_profile_point,
    follower_state,
    knife_radius,
    pressure_angle,
    roller_pitch_radius,
    roller_profile_point,
)
from mechanismlab.kinematics.frames import FrameState, Pivot, ScalarReadout, Segment, VectorMark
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
    minimum_pinion_teeth,
    sliding_velocity,
    speed_ratio_external,
    worm_lead,
    worm_ratio,
)

_DISC = {"cam-terminology", "radial-cam", "knife-edge-follower", "cam-knife-edge"}
_ROLLER = {"roller-follower-type", "cam-roller"}
_FLAT = {"flat-faced-follower-type", "cam-flat-faced"}
_DIAGRAM = {"uniform-velocity-motion", "shm-motion", "uar-motion"}
_CAM = _DISC | _ROLLER | _FLAT | _DIAGRAM | {"cylindrical-cam", "wedge-cam"}

_GEAR = {
    "friction-wheels", "spur-gears", "helical-gears", "bevel-gears", "worm-gears",
    "law-of-gearing", "involute-profile", "cycloidal-profile", "gear-sliding", "gear-interference",
    "simple-gear-train", "compound-gear-train", "reverted-train", "epicyclic-train",
}

_LAW_NAME = {0: "uniform velocity", 1: "simple harmonic", 2: "uniform acceleration and retardation"}


def machinery_frame(code, params, time, theta, omega, alpha) -> FrameState | None:
    if code in _CAM:
        return _cam(code, params, time, theta, omega, alpha)
    if code in _GEAR:
        return _gear(code, params, time, theta, omega, alpha)
    return None


def _law(code: str, params: dict) -> int:
    fixed = {"uniform-velocity-motion": 0, "shm-motion": 1, "uar-motion": 2}
    if code in fixed:
        return fixed[code]
    if "motion_law" in params:
        return int(round(params["motion_law"]))
    return 1


def _cam(code, params, time, theta, omega, alpha) -> FrameState:
    if code == "wedge-cam":
        return _wedge(params, time, theta, omega, alpha)
    law = _law(code, params)
    state = follower_state(
        law, float(params["lift_mm"]), float(params["rise_deg"]), float(params["dwell_deg"]),
        float(params["return_deg"]), float(params["outer_dwell_deg"]), theta, omega,
    )
    if code in _DIAGRAM:
        return _diagram(code, params, state, law, time, theta, omega, alpha)
    if code == "cylindrical-cam":
        return _cylindrical(params, state, law, time, theta, omega, alpha)
    return _disc(code, params, state, law, time, theta, omega, alpha)


def _intervals(params) -> tuple[float, float, float, float]:
    return (
        float(params["rise_deg"]), float(params["dwell_deg"]),
        float(params["return_deg"]), float(params["outer_dwell_deg"]),
    )


def _motion_scalars(state, law: int, params) -> list[ScalarReadout]:
    rise, dwell, ret, outer = _intervals(params)
    return [
        ScalarReadout("s", "Follower displacement", state.displacement, "mm"),
        ScalarReadout("v", "Follower velocity", state.velocity, "mm/s"),
        ScalarReadout("a", "Follower acceleration", state.acceleration, "mm/s²"),
        ScalarReadout("law", "Motion law (0 UV, 1 SHM, 2 parabolic)", float(law), "", 0),
        ScalarReadout("sum", "Rise + dwell + return + outer dwell", rise + dwell + ret + outer, "deg", 1),
        ScalarReadout("segment", "1 rise, 2 dwell, 3 return, 4 outer", float({"rise": 1, "dwell": 2, "return": 3, "outer dwell": 4}[state.segment]), "", 0),
    ]


def _finish(time, theta, omega, alpha, message, links, pivots, scalars, x, y, vx, vy, ax, ay, vectors=None) -> FrameState:
    return FrameState(
        time_s=time, theta_rad=theta, omega_rad_s=omega, alpha_rad_s2=alpha,
        message=message, presentation="model", links=links, pivots=pivots,
        vectors=vectors or [], scalars=scalars,
        trace_x_mm=x, trace_y_mm=y, x_mm=x, y_mm=y,
        vx_mm_s=vx, vy_mm_s=vy, ax_mm_s2=ax, ay_mm_s2=ay,
        speed_mm_s=math.hypot(vx or 0.0, vy or 0.0),
        accel_mm_s2=ax if ay == 0 else math.hypot(ax or 0.0, ay or 0.0),
        valid=True,
    )


def _diagram(code, params, state, law, time, theta, omega, alpha) -> FrameState:
    width = 160.0
    total = math.radians(sum(_intervals(params)))
    samples = _sample_motion(law, params, 73)
    points = [(width * (index / (len(samples) - 1)), sample.displacement) for index, sample in enumerate(samples)]
    phi = theta % total if total else 0.0
    if phi < 0:
        phi += total
    cursor = width * phi / total if total else 0.0
    links = _polyline(points, "Displacement", "coupler")
    links.append(Segment("Stroke", 190, 0, 190, params["lift_mm"] + 8, "ground"))
    links.append(Segment("Follower", 182, state.displacement, 198, state.displacement, "output"))
    message = (
        f"{_LAW_NAME[law].capitalize()} on the rise. "
        "The curve is s(θ) and the follower on the right uses the same displacement."
    )
    scalars = _motion_scalars(state, law, params)
    return _finish(
        time, theta, omega, alpha, message, links,
        [Pivot("Start", 0, 0, True), Pivot("Follower", 190, state.displacement, False)],
        scalars, state.displacement, 0.0, state.velocity, 0.0, state.acceleration, 0.0,
        [VectorMark("v", 190, state.displacement, 0.0, state.velocity, "velocity"),
         VectorMark("a", 190, state.displacement, 0.0, state.acceleration, "acceleration")],
    )


def _cylindrical(params, state, law, time, theta, omega, alpha) -> FrameState:
    radius = float(params["base_mm"])
    circ = 2.0 * math.pi * radius
    samples = _sample_motion(law, params, 73)
    groove = [(circ * index / (len(samples) - 1), sample.displacement) for index, sample in enumerate(samples)]
    total = math.radians(sum(_intervals(params)))
    phi = theta % total
    if phi < 0:
        phi += total
    x = circ * phi / total if total else 0.0
    links = [
        Segment("Developed base", 0, 0, circ, 0, "ground"),
        Segment("Developed top", 0, params["lift_mm"], circ, params["lift_mm"], "ground"),
    ]
    links.extend(_polyline(groove, "Groove", "input"))
    links.append(Segment("Follower", x, state.displacement, x, state.displacement + 18, "output"))
    message = (
        f"The cylinder is unwrapped. Its circumference is 2πR = {circ:.1f} mm and the groove is s(θ). "
        "The follower moves parallel to the cylinder axis."
    )
    scalars = _motion_scalars(state, law, params)
    scalars.append(ScalarReadout("circ", "Developed circumference", circ, "mm", 1))
    return _finish(
        time, theta, omega, alpha, message, links,
        [Pivot("Follower", x, state.displacement, False)],
        scalars, state.displacement, 0.0, state.velocity, 0.0, state.acceleration, 0.0,
    )


def _wedge(params, time, theta, omega, alpha) -> FrameState:
    base = float(params["base_mm"])
    lift = float(params["lift_mm"])
    stroke = float(params["stroke_mm"])
    if stroke <= 0:
        raise ConfigurationError("The wedge stroke must be positive.")
    travel = stroke * (1.0 - math.cos(theta)) / 2.0
    travel_v = stroke * math.sin(theta) * omega / 2.0
    rise = lift * travel / stroke
    velocity = lift * travel_v / stroke
    acceleration = lift * (stroke * math.cos(theta) * omega * omega / 2.0) / stroke
    height = base + rise
    slope = math.degrees(math.atan2(lift, stroke))
    links = [
        Segment("Guide", -20, 0, stroke + 20, 0, "ground"),
        Segment("Wedge sole", -travel, 0, stroke - travel, 0, "input"),
        Segment("Wedge face", -travel, base, stroke - travel, base + lift, "input"),
        Segment("Wedge end", stroke - travel, 0, stroke - travel, base + lift, "input"),
        Segment("Follower", -6, height, 6, height, "output"),
        Segment("Stem", 0, height, 0, height + 28, "output"),
    ]
    message = "The wedge translates. Along a uniform incline the follower rise is (lift / stroke) × x."
    scalars = [
        ScalarReadout("x", "Wedge travel", travel, "mm"),
        ScalarReadout("s", "Follower rise", rise, "mm"),
        ScalarReadout("v", "Follower velocity", velocity, "mm/s"),
        ScalarReadout("a", "Follower acceleration", acceleration, "mm/s²"),
        ScalarReadout("pressure", "Face angle", slope, "deg", 2),
    ]
    return _finish(
        time, theta, omega, alpha, message, links,
        [Pivot("Contact", 0, height, False)],
        scalars, rise, height, velocity, 0.0, acceleration, 0.0,
        [VectorMark("v", 0, height, 0.0, velocity, "velocity")],
    )


def _disc(code, params, state, law, time, theta, omega, alpha) -> FrameState:
    base = float(params["base_mm"])
    roller = float(params.get("roller_mm", 0.0))
    samples = _sample_motion(law, params, 90)
    profile = []
    pitch = []
    total = math.radians(sum(_intervals(params)))
    for index, sample in enumerate(samples):
        phi = total * index / (len(samples) - 1)
        # Keep the sample angle inside the motion period used by follower_state.
        if code in _ROLLER:
            radius = roller_pitch_radius(base, roller, sample.displacement)
            point = roller_profile_point(phi, radius, sample.ds_dphi, sample.d2s_dphi2, roller)
            profile.append(_to_follower(point[0], point[1], theta))
            pitch.append(_to_follower(radius * math.cos(phi), radius * math.sin(phi), theta))
        elif code in _FLAT:
            point = flat_profile_point(phi, base, sample)
            profile.append(_to_follower(point[0], point[1], theta))
        else:
            radius = knife_radius(base, sample.displacement)
            profile.append(_to_follower(radius * math.cos(phi), radius * math.sin(phi), theta))
    contact = knife_radius(base, state.displacement)
    links = _polyline(_circle_points(0, 0, base, 48), "Base circle", "ground")
    links.extend(_polyline(profile, "Profile", "input"))
    links.append(Segment("Cam mark", 0, 0, *_to_follower(base, 0, theta), "input"))
    pivots = [Pivot("Cam", 0, 0, True)]
    scalars = _motion_scalars(state, law, params)
    if code in _ROLLER:
        centre = roller_pitch_radius(base, roller, state.displacement)
        links.extend(_polyline(pitch, "Pitch curve", "coupler"))
        links.extend(_polyline(_circle_points(0, centre, roller, 24), "Roller", "output"))
        links.append(Segment("Stem", 0, centre, 0, centre + 30, "output"))
        surface = roller_profile_point(
            theta, centre, state.ds_dphi, state.d2s_dphi2, roller,
        )
        surface = _to_follower(*surface, theta)
        scalars.append(ScalarReadout("prime", "Prime-circle radius", base + roller, "mm", 2))
        scalars.append(ScalarReadout("pitch", "Pitch radius", centre, "mm", 2))
        scalars.append(ScalarReadout("profile", "Profile radius at this angle", math.hypot(*surface), "mm", 2))
        y = centre
        message = "The pitch curve is the roller centre. The profile is that curve offset inward by the roller radius."
    elif code in _FLAT:
        offset = flat_face_offset(state)
        half = _flat_half_width(law, params, base)
        y = contact
        links.append(Segment("Face", -half, y, half, y, "output"))
        links.append(Segment("Stem", 0, y, 0, y + 28, "output"))
        links.append(Segment("Contact offset", 0, y, offset, y, "coupler"))
        scalars.append(ScalarReadout("offset", "Contact offset from the stem", offset, "mm", 2))
        scalars.append(ScalarReadout("face", "Required face half-width", half, "mm", 2))
        message = "The profile is the envelope of the flat face. The face must cover the contact offset on both flanks."
    else:
        y = contact
        links.append(Segment("Follower", -4, y, 4, y, "output"))
        links.append(Segment("Stem", 0, y, 0, y + 28, "output"))
        scalars.append(ScalarReadout("radius", "Profile radius", contact, "mm", 2))
        message = "Knife-edge profile: the radius at cam angle θ is the base radius plus s(θ)."
    scalars.append(ScalarReadout("pressure", "Pressure angle", pressure_angle(base if code not in _ROLLER else base + roller, state), "deg", 2))
    return _finish(
        time, theta, omega, alpha, message, links, pivots, scalars,
        0.0, y, 0.0, state.velocity, 0.0, state.acceleration,
        [VectorMark("v", 0, y, 0.0, state.velocity, "velocity"),
         VectorMark("a", 0, y, 0.0, state.acceleration, "acceleration")],
    )


def _flat_half_width(law, params, base) -> float:
    widest = 0.0
    for sample in _sample_motion(law, params, 90):
        if not (base + sample.displacement + sample.d2s_dphi2 > 1e-6):
            raise ConfigurationError(
                "The flat face cannot follow this law: the cam would have to be concave. "
                "Increase the base circle or reduce the lift."
            )
        widest = max(widest, abs(sample.ds_dphi))
    return max(widest, 4.0)


def _sample_motion(law, params, count):
    total = math.radians(sum(_intervals(params)))
    samples = []
    for index in range(count):
        phi = total * index / (count - 1)
        samples.append(follower_state(
            law, float(params["lift_mm"]), float(params["rise_deg"]), float(params["dwell_deg"]),
            float(params["return_deg"]), float(params["outer_dwell_deg"]), phi, 0.0,
        ))
    return samples


def _to_follower(x: float, y: float, theta: float) -> tuple[float, float]:
    """Rotate a cam-body point so the body angle θ sits on the upward follower axis."""
    sine, cosine = math.sin(theta), math.cos(theta)
    return x * sine - y * cosine, x * cosine + y * sine


def _circle_points(cx, cy, radius, count) -> list[tuple[float, float]]:
    return [
        (cx + radius * math.cos(2 * math.pi * i / count), cy + radius * math.sin(2 * math.pi * i / count))
        for i in range(count + 1)
    ]


def _polyline(points, name, role) -> list[Segment]:
    return [
        Segment(name, x1, y1, x2, y2, role)
        for (x1, y1), (x2, y2) in zip(points, points[1:])
    ]


def _gear(code, params, time, theta, omega, alpha) -> FrameState:
    if code == "friction-wheels":
        return _friction(params, time, theta, omega, alpha)
    if code == "worm-gears":
        return _worm(params, time, theta, omega, alpha)
    if code == "bevel-gears":
        return _bevel(params, time, theta, omega, alpha)
    if code == "epicyclic-train":
        return _epicyclic(params, time, theta, omega, alpha)
    if code == "compound-gear-train":
        return _compound(params, time, theta, omega, alpha, reverted=False)
    if code == "reverted-train":
        return _compound(params, time, theta, omega, alpha, reverted=True)
    return _pair(code, params, time, theta, omega, alpha)


def _friction(params, time, theta, omega, alpha) -> FrameState:
    d1, d2 = float(params["d1_mm"]), float(params["d2_mm"])
    r1, r2 = d1 / 2.0, d2 / 2.0
    ratio = speed_ratio_external(d1, d2)
    centre = (d1 + d2) / 2.0
    phi = ratio * theta
    links = _polyline(_circle_points(0, 0, r1, 48), "Wheel 1", "input")
    links.extend(_polyline(_circle_points(centre, 0, r2, 48), "Wheel 2", "output"))
    links.append(Segment("Mark 1", 0, 0, r1 * math.cos(theta), r1 * math.sin(theta), "input"))
    links.append(Segment("Mark 2", centre, 0, centre + r2 * math.cos(phi), r2 * math.sin(phi), "output"))
    message = "External friction wheels roll without slip: ω2/ω1 = −d1/d2 and the centre distance is (d1 + d2)/2."
    # speed_ratio_external(d1, d2) = -d1/d2, which is ω2/ω1 = -d1/d2. The syllabus writes ω1/ω2 = -d2/d1. Same statement.
    return _finish(
        time, theta, omega, alpha, message, links,
        [Pivot("O1", 0, 0, True), Pivot("O2", centre, 0, True), Pivot("Contact", r1, 0, False)],
        [
            ScalarReadout("ratio", "Speed ratio ω2/ω1", ratio, "", 4),
            ScalarReadout("a", "Centre distance", centre, "mm", 2),
            ScalarReadout("omega2", "Driven angular velocity", ratio * omega, "rad/s", 4),
        ],
        r2 * phi, 0.0, r2 * ratio * omega, 0.0, 0.0, 0.0,
    )


def _pair(code, params, time, theta, omega, alpha) -> FrameState:
    z1, z2 = float(params["z1"]), float(params["z2"])
    module = float(params["module_mm"])
    pressure = float(params.get("pressure_deg", 20.0))
    if code == "helical-gears":
        centre = helical_centre_distance(module, z1, z2, float(params["helix_deg"]))
        r1 = centre * z1 / (z1 + z2)
        r2 = centre * z2 / (z1 + z2)
    else:
        centre = centre_distance(module, z1, z2)
        r1, r2 = module * z1 / 2.0, module * z2 / 2.0
    ratio = speed_ratio_external(z1, z2)
    phi = ratio * theta
    links = _gear_body(0, 0, r1, module if code != "helical-gears" else r1 * 2 / z1, pressure, z1, theta, "input", code)
    links.extend(_gear_body(centre, 0, r2, module if code != "helical-gears" else r2 * 2 / z2, pressure, z2, math.pi + phi, "output", code))
    scalars = [
        ScalarReadout("ratio", "Speed ratio ω2/ω1", ratio, "", 4),
        ScalarReadout("a", "Centre distance", centre, "mm", 2),
        ScalarReadout("pitch", "Circular pitch", math.pi * module, "mm", 3),
        ScalarReadout("omega2", "Driven angular velocity", ratio * omega, "rad/s", 4),
    ]
    message = "External mesh. The pitch circles roll on each other and the speed ratio is −z1/z2."
    if code == "helical-gears":
        helix = float(params["helix_deg"])
        scalars.append(ScalarReadout("helix", "Helix angle", helix, "deg", 2))
        message = (
            "The module is the normal module, so the centre distance is m_n (z1 + z2) / (2 cos β). "
            "A spur formula is not used."
        )
    if code == "law-of-gearing":
        message = "The line of action is the common normal. It passes through the pitch point, so the speed ratio stays constant."
        links.extend(_line_of_action(r1, r2, pressure))
    if code == "involute-profile":
        message = "The flank is the involute of the base circle. The base radius is the pitch radius times cos of the pressure angle."
        scalars.append(ScalarReadout("base1", "Pinion base radius", r1 * math.cos(math.radians(pressure)), "mm", 2))
    if code == "cycloidal-profile":
        message = "The face is an epicycloid and the flank is a hypocycloid of a generating circle with radius one quarter of the pitch radius."
    if code == "gear-sliding":
        u = r1 * math.sin(math.radians(pressure)) * math.sin(theta)
        slide = sliding_velocity(u, omega, ratio * omega)
        scalars.append(ScalarReadout("u", "Distance from the pitch point", u, "mm", 2))
        scalars.append(ScalarReadout("slide", "Velocity of sliding", slide, "mm/s", 2))
        message = "Sliding is zero at the pitch point and grows with the distance from it: (ω1 + ω2) times that distance."
        links.extend(_line_of_action(r1, r2, pressure))
    if code == "gear-interference":
        clash = interferes(module, z1, z2, pressure)
        least = minimum_pinion_teeth(pressure)
        scalars.append(ScalarReadout("least", "Minimum pinion teeth against a rack", float(least), "", 0))
        scalars.append(ScalarReadout("clash", "Interference (1 yes, 0 no)", 1.0 if clash else 0.0, "", 0))
        message = (
            "The wheel addendum reaches past the pinion base-circle tangent, so the teeth interfere."
            if clash else
            "Contact stays outside the base circles, so this pair does not interfere. "
            f"A pinion against a rack still needs at least {least} teeth at this pressure angle."
        )
    if code == "simple-gear-train":
        message = "This train is one external mesh, so the train value is −z1/z2. An idler is not among the parameters of this topic."
    return _finish(
        time, theta, omega, alpha, message, links,
        [Pivot("O1", 0, 0, True), Pivot("O2", centre, 0, True), Pivot("Pitch point", r1, 0, False)],
        scalars, r2 * phi, 0.0, r2 * ratio * omega, 0.0, 0.0, 0.0,
    )


def _line_of_action(r1, r2, pressure_deg) -> list[Segment]:
    phi = math.radians(pressure_deg)
    length = r1 * math.sin(phi)
    # Direction (sin φ, cos φ) through the pitch point (r1, 0).
    x, y = r1, 0.0
    dx, dy = math.sin(phi), math.cos(phi)
    return [Segment("Line of action", x - length * dx, y - length * dy, x + length * dx, y + length * dy, "coupler")]


def _gear_body(cx, cy, radius, module, pressure, teeth, rotation, role, code) -> list[Segment]:
    links = _polyline(_circle_points(cx, cy, radius, 40), "Pitch", role)
    if code == "cycloidal-profile":
        links.extend(_cycloid_tooth(cx, cy, radius, module, rotation, role))
    elif code in {"spur-gears", "involute-profile", "law-of-gearing", "gear-sliding", "gear-interference"}:
        links.extend(_involute_tooth(cx, cy, radius, module, pressure, teeth, rotation, role))
    else:
        links.append(Segment(
            "Mark", cx, cy,
            cx + radius * math.cos(rotation), cy + radius * math.sin(rotation), role,
        ))
    return links


def _involute_tooth(cx, cy, radius, module, pressure, teeth, rotation, role) -> list[Segment]:
    phi = math.radians(pressure)
    base = radius * math.cos(phi)
    if base <= 1.0:
        return []
    addendum = radius + module
    t_pitch = math.tan(phi)
    t_tip = math.sqrt(max((addendum / base) ** 2 - 1.0, t_pitch ** 2))
    px, py = involute_point(base, t_pitch)
    delta = rotation - math.pi / (2.0 * teeth) - math.atan2(py, px)
    flank = []
    steps = 7
    for index in range(steps + 1):
        t = t_tip * index / steps
        x, y = involute_point(base, t)
        flank.append(_turn(x, y, delta))
    other = [_reflect(x, y, rotation) for x, y in flank]
    points = flank + list(reversed(other))
    root = base
    dedendum = max(radius - 1.25 * module, radius * 0.2)
    links = [Segment("Root", cx + dedendum * math.cos(rotation), cy + dedendum * math.sin(rotation),
                     cx + root * math.cos(rotation - math.pi / (2 * teeth)),
                     cy + root * math.sin(rotation - math.pi / (2 * teeth)), role)]
    return links + _polyline([(cx + x, cy + y) for x, y in points], "Tooth", role)


def _cycloid_tooth(cx, cy, radius, module, rotation, role) -> list[Segment]:
    generating = radius / 4.0
    face = []
    flank = []
    for index in range(1, 9):
        phi = 0.15 * index
        ex, ey = epicycloid_point(radius, generating, phi)
        if math.hypot(ex, ey) > radius + module:
            break
        face.append((ex, ey))
        hx, hy = hypocycloid_point(radius, generating, phi)
        if math.hypot(hx, hy) < radius - 1.25 * module:
            break
        flank.append((hx, hy))
    turned = [_turn(x, y, rotation) for x, y in flank[::-1] + [(radius, 0.0)] + face]
    return _polyline([(cx + x, cy + y) for x, y in turned], "Cycloid", role)


def _turn(x, y, angle) -> tuple[float, float]:
    c, s = math.cos(angle), math.sin(angle)
    return x * c - y * s, x * s + y * c


def _reflect(x, y, axis) -> tuple[float, float]:
    radius = math.hypot(x, y)
    mirrored = 2.0 * axis - math.atan2(y, x)
    return radius * math.cos(mirrored), radius * math.sin(mirrored)


def _compound(params, time, theta, omega, alpha, reverted: bool) -> FrameState:
    z1, z2 = float(params["z1"]), float(params["z2"])
    z3, z4 = float(params["z3"]), float(params["z4"])
    module = float(params["module_mm"])
    if reverted and abs((z1 + z2) - (z3 + z4)) > 1e-6:
        raise ConfigurationError(
            "A reverted train needs z1 + z2 = z3 + z4 when both meshes use the same module. "
            "The centre distances would not match."
        )
    ratio = compound_ratio(z1, z2, z3, z4)
    r1, r2 = module * z1 / 2, module * z2 / 2
    r3, r4 = module * z3 / 2, module * z4 / 2
    first = speed_ratio_external(z1, z2)
    if reverted:
        centre = r1 + r2
        places = [(0, 0, r1, theta), (centre, 0, r2, first * theta), (centre, 0, r3, first * theta), (0, 0, r4, ratio * theta)]
        message = "Input and output are coaxial. Two external meshes make the train value (z1/z2) × (z3/z4)."
    else:
        lay = r1 + r2
        last = lay + r3 + r4
        places = [(0, 0, r1, theta), (lay, 0, r2, first * theta), (lay, 0, r3, first * theta), (last, 0, r4, ratio * theta)]
        message = "Gears 2 and 3 share a shaft. The train value is (z1/z2) × (z3/z4), positive because each external mesh reverses the sense."
    links = []
    pivots = []
    for index, (cx, cy, radius, angle) in enumerate(places, start=1):
        links.extend(_polyline(_circle_points(cx, cy, radius, 36), f"Gear {index}", "input" if index == 1 else "output"))
        links.append(Segment(f"Mark {index}", cx, cy, cx + radius * math.cos(angle), cy + radius * math.sin(angle), "coupler"))
        pivots.append(Pivot(f"O{index}", cx, cy, True))
    return _finish(
        time, theta, omega, alpha, message, links, pivots,
        [
            ScalarReadout("ratio", "Train value ω4/ω1", ratio, "", 4),
            ScalarReadout("omega4", "Output angular velocity", ratio * omega, "rad/s", 4),
            ScalarReadout("a", "First centre distance", r1 + r2, "mm", 2),
        ],
        (r4 * ratio * theta), 0.0, r4 * ratio * omega, 0.0, 0.0, 0.0,
    )


def _bevel(params, time, theta, omega, alpha) -> FrameState:
    z1, z2 = float(params["z1"]), float(params["z2"])
    shaft = float(params["shaft_deg"])
    gamma = bevel_pitch_angle(z1, z2, shaft)
    gamma2 = shaft - gamma
    ratio = speed_ratio_external(z1, z2)
    r1, r2 = z1, z2  # one millimetre per tooth; the module cancels in the cone angle
    slant = r1 / max(math.sin(math.radians(gamma)), 1e-6)
    links = _cone(0.0, gamma, slant, "Pinion")
    links.extend(_cone(shaft, gamma2, slant, "Wheel"))
    # End-view marks so the speed ratio is visible as rotation.
    links.extend(_polyline(_circle_points(-r1 - 20, 0, r1 * 0.35, 24), "Pinion end", "input"))
    links.append(Segment("Pinion mark", -r1 - 20, 0, -r1 - 20 + r1 * 0.35 * math.cos(theta), r1 * 0.35 * math.sin(theta), "input"))
    wheel_x = slant * math.cos(math.radians(shaft)) + r2 * 0.45
    wheel_y = slant * math.sin(math.radians(shaft))
    links.extend(_polyline(_circle_points(wheel_x, wheel_y, r2 * 0.25, 24), "Wheel end", "output"))
    links.append(Segment(
        "Wheel mark", wheel_x, wheel_y,
        wheel_x + r2 * 0.25 * math.cos(ratio * theta), wheel_y + r2 * 0.25 * math.sin(ratio * theta), "output",
    ))
    message = (
        f"Pitch-cone angle of the pinion is {gamma:.2f}°. "
        "At a 90° shaft angle, tan of that angle is z1/z2. There is no parallel-shaft centre distance."
    )
    return _finish(
        time, theta, omega, alpha, message, links,
        [Pivot("Apex", 0, 0, True)],
        [
            ScalarReadout("gamma", "Pinion pitch angle", gamma, "deg", 2),
            ScalarReadout("gamma2", "Wheel pitch angle", gamma2, "deg", 2),
            ScalarReadout("ratio", "Speed ratio ω2/ω1", ratio, "", 4),
        ],
        r2 * ratio * theta, 0.0, r2 * ratio * omega, 0.0, 0.0, 0.0,
    )


def _cone(axis_deg, pitch_deg, slant, name) -> list[Segment]:
    axis = math.radians(axis_deg)
    upper = axis + math.radians(pitch_deg)
    lower = axis - math.radians(pitch_deg)
    return [
        Segment(name, 0, 0, slant * math.cos(upper), slant * math.sin(upper), "input"),
        Segment(name, 0, 0, slant * math.cos(lower), slant * math.sin(lower), "input"),
        Segment(name, slant * math.cos(upper), slant * math.sin(upper), slant * math.cos(lower), slant * math.sin(lower), "coupler"),
    ]


def _worm(params, time, theta, omega, alpha) -> FrameState:
    starts = float(params["starts"])
    teeth = float(params["z2"])
    module = float(params["module_mm"])
    ratio = worm_ratio(starts, teeth)
    lead = worm_lead(starts, module)
    wheel_r = module * teeth / 2.0
    worm_r = max(4.0 * module, 8.0)  # display radius; the syllabus parameters do not fix the worm diameter
    centre = worm_r + wheel_r
    links = [
        Segment("Worm axis", -30, 0, 30, 0, "ground"),
        Segment("Worm", -24, worm_r, 24, worm_r, "input"),
        Segment("Worm", -24, -worm_r, 24, -worm_r, "input"),
        Segment("Thread", -20, -worm_r, 20, worm_r, "input"),
    ]
    links.extend(_polyline(_circle_points(0, centre, wheel_r, 48), "Wheel", "output"))
    links.append(Segment(
        "Wheel mark", 0, centre,
        wheel_r * math.cos(ratio * theta), centre + wheel_r * math.sin(ratio * theta), "output",
    ))
    message = (
        f"One turn of the worm advances the wheel by {starts:.0f} tooth(s). "
        f"The lead is starts × π × axial module. The worm diameter drawn here is only a display size."
    )
    return _finish(
        time, theta, omega, alpha, message, links,
        [Pivot("Worm", 0, 0, True), Pivot("Wheel", 0, centre, True)],
        [
            ScalarReadout("ratio", "Speed ratio ω_wheel/ω_worm", ratio, "", 4),
            ScalarReadout("lead", "Lead", lead, "mm", 2),
            ScalarReadout("axial", "Axial pitch", math.pi * module, "mm", 3),
            ScalarReadout("omega2", "Wheel angular velocity", ratio * omega, "rad/s", 4),
        ],
        wheel_r * ratio * theta, 0.0, wheel_r * ratio * omega, 0.0, 0.0, 0.0,
    )


def _epicyclic(params, time, theta, omega, alpha) -> FrameState:
    sun = float(params["sun_teeth"])
    planet = float(params["planet_teeth"])
    ring = float(params["ring_teeth"])
    carrier_speed, planet_speed = epicyclic_ring_fixed(sun, planet, ring, omega if abs(omega) > 1e-9 else 1.0)
    carrier_ratio = carrier_speed / (omega if abs(omega) > 1e-9 else 1.0)
    planet_ratio = planet_speed / (omega if abs(omega) > 1e-9 else 1.0)
    r_s, r_p, r_r = sun, planet, ring
    arm = carrier_ratio * theta
    cx, cy = (r_s + r_p) * math.cos(arm), (r_s + r_p) * math.sin(arm)
    spin = planet_ratio * theta
    links = _polyline(_circle_points(0, 0, r_s, 36), "Sun", "input")
    links.extend(_polyline(_circle_points(0, 0, r_r, 64), "Ring", "ground"))
    links.extend(_polyline(_circle_points(cx, cy, r_p, 28), "Planet", "output"))
    links.append(Segment("Carrier", 0, 0, cx, cy, "coupler"))
    links.append(Segment("Sun mark", 0, 0, r_s * math.cos(theta), r_s * math.sin(theta), "input"))
    links.append(Segment("Planet mark", cx, cy, cx + r_p * math.cos(spin), cy + r_p * math.sin(spin), "output"))
    message = (
        "The ring is fixed and the sun is the input. "
        "The tabular method then gives ω_carrier / ω_sun = z_sun / (z_sun − z_ring)."
    )
    return _finish(
        time, theta, omega, alpha, message, links,
        [Pivot("Sun", 0, 0, True), Pivot("Planet", cx, cy, False)],
        [
            ScalarReadout("ratio", "Carrier / sun", carrier_ratio, "", 4),
            ScalarReadout("planet", "Planet / sun", planet_ratio, "", 4),
            ScalarReadout("omega_c", "Carrier angular velocity", carrier_ratio * omega, "rad/s", 4),
        ],
        cx, cy, -(r_s + r_p) * math.sin(arm) * carrier_ratio * omega, (r_s + r_p) * math.cos(arm) * carrier_ratio * omega,
        0.0, 0.0,
    )
