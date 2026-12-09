"""Joint and constraint pictures. The moving point obeys the joint's own equation."""

from __future__ import annotations

import math

from mechanismlab.kinematics.frames import FrameState, Pivot, ScalarReadout, Segment, VectorMark


def _state(time, theta, omega, alpha, message, links, pivots, scalars, trace=None, vectors=None, point=None):
    px = py = vx = vy = None
    if point is not None:
        px, py = point[0], point[1]
        if len(point) > 2:
            vx, vy = point[2], point[3]
    return FrameState(
        time_s=time,
        theta_rad=theta,
        omega_rad_s=omega,
        alpha_rad_s2=alpha,
        message=message,
        presentation="model",
        links=links,
        pivots=pivots,
        vectors=vectors or [],
        scalars=scalars,
        trace_x_mm=trace[0] if trace else px,
        trace_y_mm=trace[1] if trace else py,
        x_mm=px,
        y_mm=py,
        vx_mm_s=vx,
        vy_mm_s=vy,
        speed_mm_s=math.hypot(vx, vy) if vx is not None and vy is not None else None,
    )


def concept_frame(code: str, time: float, theta: float, omega: float, alpha: float, params: dict) -> FrameState | None:
    lead = 10.0  # mm per revolution, the screw used in the joint picture
    if code == "sliding-pair":
        travel = 70.0 * math.sin(theta)
        return _state(
            time, theta, omega, alpha,
            "A sliding pair allows one translation. The block coordinate is 70 sin θ mm.",
            [Segment("Guide", -90, 0, 90, 0, "ground"), Segment("Block", travel - 12, -10, travel + 12, -10, "output"),
             Segment("Block top", travel - 12, 10, travel + 12, 10, "output")],
            [Pivot("Guide", 0, 0, True)],
            [ScalarReadout("s", "Slider position", travel, "mm")],
            trace=(travel, 0.0),
            point=(travel, 0.0, 70.0 * math.cos(theta) * omega, 0.0),
        )
    if code == "turning-pair":
        radius = 60.0
        x, y = radius * math.cos(theta), radius * math.sin(theta)
        return _state(
            time, theta, omega, alpha,
            "A turning pair allows one rotation. The pin stays on a circle.",
            [Segment("Arm", 0, 0, x, y, "input")],
            [Pivot("O", 0, 0, True), Pivot("P", x, y, False)],
            [ScalarReadout("r", "Pin radius", radius, "mm", 1)],
            point=(x, y, -omega * y, omega * x),
        )
    if code == "screw-pair":
        advance = lead * theta / (2.0 * math.pi)
        return _state(
            time, theta, omega, alpha,
            f"One turn of this screw advances the nut by the lead, {lead:.0f} mm. x = lead · θ / 2π.",
            [Segment("Screw", -20, 0, 160, 0, "ground"), Segment("Nut", advance, -12, advance + 16, 12, "output")],
            [Pivot("Start", 0, 0, True)],
            [ScalarReadout("x", "Nut advance", advance, "mm"), ScalarReadout("lead", "Lead", lead, "mm", 1)],
            trace=(advance, 0.0),
            point=(advance, 0.0, lead * omega / (2.0 * math.pi), 0.0),
        )
    if code == "rolling-pair":
        r1, r2 = 40.0, 20.0
        # External contact: the second wheel turns opposite, ω2/ω1 = −r1/r2.
        ratio = -r1 / r2
        phi = ratio * theta
        return _state(
            time, theta, omega, alpha,
            "Pure rolling of external wheels: ω1/ω2 = −d2/d1. Here d1 = 40 mm and d2 = 20 mm.",
            [
                Segment("Wheel 1 mark", 0, 0, r1 * math.cos(theta), r1 * math.sin(theta), "input"),
                Segment("Wheel 2 mark", r1 + r2, 0, r1 + r2 + r2 * math.cos(phi), r2 * math.sin(phi), "output"),
            ],
            [Pivot("O1", 0, 0, True), Pivot("O2", r1 + r2, 0, True), Pivot("Contact", r1, 0, False)],
            [ScalarReadout("ratio", "Speed ratio ω2/ω1", ratio, "", 3)],
            point=(r1, 0.0),
        )
    if code == "flexible-link":
        r1, r2 = 36.0, 18.0
        ratio = -r1 / r2
        return _state(
            time, theta, omega, alpha,
            "Open belt: the pulleys turn in opposite senses and ω1/ω2 = −d2/d1.",
            [
                Segment("Pulley 1", 0, 0, r1 * math.cos(theta), r1 * math.sin(theta), "input"),
                Segment("Pulley 2", 120, 0, 120 + r2 * math.cos(ratio * theta), r2 * math.sin(ratio * theta), "output"),
                Segment("Span", r1, 8, 120 - r2, 8, "coupler"),
            ],
            [Pivot("O1", 0, 0, True), Pivot("O2", 120, 0, True)],
            [ScalarReadout("ratio", "Speed ratio ω2/ω1", ratio, "", 3)],
            point=(r1 * math.cos(theta), r1 * math.sin(theta)),
        )
    if code == "fluid-link":
        area_1, area_2 = 4.0, 2.0
        x1 = 40.0 * math.sin(theta)
        x2 = x1 * area_1 / area_2
        return _state(
            time, theta, omega, alpha,
            "Incompressible fluid link: A1 x1 = A2 x2. The areas here are 4 and 2.",
            [
                Segment("Piston 1", x1, 30, x1, 70, "input"),
                Segment("Cylinder 1", -10, 30, 50, 30, "ground"),
                Segment("Piston 2", x2, -70, x2, -30, "output"),
                Segment("Cylinder 2", -10, -30, 90, -30, "ground"),
                Segment("Pipe", 20, 30, 20, -30, "coupler"),
            ],
            [Pivot("A", 20, 0, True)],
            [ScalarReadout("x1", "Piston 1", x1, "mm"), ScalarReadout("x2", "Piston 2", x2, "mm")],
            point=(x2, -50.0, 40.0 * math.cos(theta) * omega * area_1 / area_2, 0.0),
        )
    if code == "rigid-link":
        length = 120.0
        x, y = length * math.cos(theta), length * math.sin(theta)
        return _state(
            time, theta, omega, alpha,
            "Distances on a rigid link stay constant. This bar is 120 mm at every angle.",
            [Segment("Rigid bar", 0, 0, x, y, "input")],
            [Pivot("A", 0, 0, True), Pivot("B", x, y, False)],
            [ScalarReadout("length", "Length AB", length, "mm", 1)],
            point=(x, y, -omega * y, omega * x),
        )
    if code == "link-classification":
        # Three bars of a ternary link, one rigid rotation.
        points = [(80 * math.cos(theta + offset), 80 * math.sin(theta + offset)) for offset in (0.0, 2.2, 4.0)]
        links = [
            Segment("Binary", points[0][0], points[0][1], points[1][0], points[1][1], "input"),
            Segment("Ternary", points[1][0], points[1][1], points[2][0], points[2][1], "coupler"),
            Segment("Ternary", points[2][0], points[2][1], points[0][0], points[0][1], "output"),
        ]
        return _state(
            time, theta, omega, alpha,
            "A ternary link has three elements. The three distances of this triangle are constant.",
            links,
            [Pivot("1", *points[0], False), Pivot("2", *points[1], False), Pivot("3", *points[2], False)],
            [ScalarReadout("side", "Side 1–2", math.dist(points[0], points[1]), "mm", 2)],
            point=(*points[0],),
        )
    if code in {"lower-pair", "closed-pair", "completely-constrained"}:
        x, y = 55 * math.cos(theta), 55 * math.sin(theta)
        return _state(
            time, theta, omega, alpha,
            "A closed lower pair in a plane leaves one freedom. This pin can only rotate.",
            [Segment("Link", 0, 0, x, y, "input")],
            [Pivot("Pair", 0, 0, True), Pivot("End", x, y, False)],
            [ScalarReadout("r", "Radius", 55, "mm", 1)],
            point=(x, y),
        )
    if code in {"higher-pair", "open-pair"}:
        # Cam-like contact: a circle and a flat follower at height 40 + 15 sin θ. Contact is a point.
        lift = 40.0 + 15.0 * math.sin(theta)
        return _state(
            time, theta, omega, alpha,
            "A higher pair touches on a point or a line. The follower here has one freedom, the lift.",
            [Segment("Disc radius", 0, 0, 30 * math.cos(theta), 30 * math.sin(theta), "input"),
             Segment("Follower", -40, lift, 40, lift, "output")],
            [Pivot("Cam centre", 0, 0, True), Pivot("Contact", 0, lift, False)],
            [ScalarReadout("lift", "Follower height", lift, "mm")],
            point=(0.0, lift),
        )
    if code == "spherical-pair":
        x, y = 50 * math.cos(theta), 50 * math.sin(theta)
        return _state(
            time, theta, omega, alpha,
            "A spherical pair has three rotational freedoms. This view shows one of them; the socket centre does not translate.",
            [Segment("Ball arm", 0, 0, x, y, "input")],
            [Pivot("Socket", 0, 0, True), Pivot("Arm", x, y, False)],
            [ScalarReadout("shown", "Planar angle shown", math.degrees(theta) % 360.0, "deg", 1)],
            point=(x, y),
        )
    if code in {"incompletely-constrained", "partially-constrained"}:
        # Two motions are possible. The input angle drives the rotation; a second coordinate is left free
        # and is held at the stored vertical offset so the picture shows the unused freedom.
        y = float(params.get("offset_y_mm", 0.0))
        x = 60.0 * math.cos(theta)
        return _state(
            time, theta, omega, alpha,
            "This pair does not remove every unwanted freedom. The angle is driven; the vertical offset is a second, unused freedom.",
            [Segment("Shaft", x, y, x, y + 40, "input")],
            [Pivot("Foot", x, y, False)],
            [ScalarReadout("y", "Unused offset", y, "mm")],
            point=(x, y),
        )
    if code == "successfully-constrained":
        x, y = 50.0 * math.cos(theta), 0.0
        return _state(
            time, theta, omega, alpha,
            "The shaft can lift, but the weight keeps it seated, so the motion used is rotation only.",
            [Segment("Shaft", 0, 0, x, y, "input"), Segment("Seat", -60, 0, 60, 0, "ground")],
            [Pivot("O", 0, 0, True)],
            [ScalarReadout("y", "Lift", 0.0, "mm", 1)],
            point=(x, y, -omega * 0.0, omega * 0.0),
        )
    if code == "link-motion":
        length = float(params.get("link_mm", 180.0))
        # Reference point A translates on a small circle while the link rotates at the same rate.
        ax = 30.0 * math.cos(theta)
        ay = 30.0 * math.sin(theta)
        bx = ax + length * math.cos(theta)
        by = ay + length * math.sin(theta)
        vax, vay = -omega * ay, omega * ax
        # vB = vA + ω × r_B/A, r = (length cos θ, length sin θ)
        rbx, rby = length * math.cos(theta), length * math.sin(theta)
        vbx = vax - omega * rby
        vby = vay + omega * rbx
        return _state(
            time, theta, omega, alpha,
            "v_B = v_A + ω × r_B/A. Both points are drawn from that rigid-body statement.",
            [Segment("Link", ax, ay, bx, by, "coupler")],
            [Pivot("A", ax, ay, False), Pivot("B", bx, by, False)],
            [
                ScalarReadout("vA", "Speed of A", math.hypot(vax, vay), "mm/s"),
                ScalarReadout("vB", "Speed of B", math.hypot(vbx, vby), "mm/s"),
            ],
            vectors=[
                VectorMark("vA", ax, ay, vax, vay, "velocity"),
                VectorMark("vB", bx, by, vbx, vby, "velocity"),
            ],
            point=(bx, by, vbx, vby),
        )
    if code == "centroids-axodes":
        radius = 40.0
        # No slip: the centre advances by Rθ while the wheel rotates through θ.
        centre_x = radius * theta
        contact = (centre_x, 0.0)
        return _state(
            time, theta, omega, alpha,
            "A wheel rolling without slip. The space centroid is the rail. The body centroid is the wheel circle. Their contact point is the instantaneous centre and has zero velocity.",
            [
                Segment("Rail", centre_x - 80, 0, centre_x + 80, 0, "ground"),
                Segment("Spoke", centre_x, radius, centre_x + radius * math.sin(theta), radius - radius * math.cos(theta), "input"),
            ],
            [Pivot("Centre", centre_x, radius, False), Pivot("Contact", contact[0], contact[1], False)],
            [
                ScalarReadout("v_c", "Speed of the centre", abs(radius * omega), "mm/s"),
                ScalarReadout("v_contact", "Speed of the contact point", 0.0, "mm/s", 1),
            ],
            trace=contact,
            point=(contact[0], contact[1], 0.0, 0.0),
        )
    if code == "relative-motion":
        length = 100.0
        ax, ay = 40.0 * math.cos(theta), 20.0 * math.sin(theta)
        bx, by = ax + length, ay
        vax, vay = -40.0 * math.sin(theta) * omega, 20.0 * math.cos(theta) * omega
        return _state(
            time, theta, omega, alpha,
            "Relative motion: while the link does not rotate, every point has the velocity of A. v_B − v_A = 0.",
            [Segment("Link", ax, ay, bx, by, "coupler")],
            [Pivot("A", ax, ay, False), Pivot("B", bx, by, False)],
            [ScalarReadout("v_rel", "Speed of B relative to A", 0.0, "mm/s", 1)],
            vectors=[VectorMark("vA", ax, ay, vax, vay, "velocity"), VectorMark("vB", bx, by, vax, vay, "velocity")],
            point=(bx, by, vax, vay),
        )
    return None
