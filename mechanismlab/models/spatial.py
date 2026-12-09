"""Solid drawings of Hooke's joint, the double joint, and Oldham's coupling.

The kinematics stay in analysis.py and machines.py. This module only places
the shafts, forks and spider so a student can see which part is turning.
"""

from __future__ import annotations

import math

from mechanismlab.geometry.solids import box, cylinder, scale, unit
from mechanismlab.kinematics.frames import Pivot, Segment, SolidFace


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _add(a, b, factor: float = 1.0):
    return tuple(a[i] + factor * b[i] for i in range(3))


def rotate(vector, axis, angle: float):
    """Rotate ``vector`` about a unit ``axis`` by ``angle`` radians."""
    cosine, sine = math.cos(angle), math.sin(angle)
    crossed = _cross(axis, vector)
    dotted = _dot(axis, vector)
    return tuple(
        vector[i] * cosine + crossed[i] * sine + axis[i] * dotted * (1.0 - cosine) for i in range(3)
    )


def input_pin(theta: float):
    """Spider arm held by the input yoke. It is perpendicular to the input shaft."""
    return (0.0, math.cos(theta), math.sin(theta))


def spider_pin(pin, shaft):
    """The other spider arm: perpendicular to ``pin`` and to the shaft."""
    return unit(_cross(pin, shaft))


def _basis(shaft, pin):
    normal = unit(_cross(shaft, pin))
    return shaft, pin, normal


def _yoke(joint, outward, pin, role: str, name: str) -> list[SolidFace]:
    shaft, arm, normal = _basis(outward, pin)
    if normal is None:
        return []
    faces: list[SolidFace] = []
    hub = _add(joint, shaft, 16.0)
    faces.extend(box(hub, shaft, arm, normal, 12.0, 9.0, 9.0, role, name))
    for sign in (-1.0, 1.0):
        ear = _add(_add(joint, arm, sign * 20.0), shaft, 6.0)
        faces.extend(box(ear, shaft, arm, normal, 10.0, 7.0, 8.0, role, name))
    return faces


def _spider(joint, first, second) -> list[SolidFace]:
    faces = cylinder(_add(joint, first, -28.0), _add(joint, first, 28.0), 4.2, "coupler", "Spider")
    faces.extend(cylinder(_add(joint, second, -28.0), _add(joint, second, 28.0), 4.2, "coupler", "Spider"))
    return faces


def _shaft(joint, outward, role: str, name: str, length: float = 78.0) -> list[SolidFace]:
    start = _add(joint, outward, 28.0)
    end = _add(joint, outward, length)
    return cylinder(start, end, 8.0, role, name)


def _fin(joint, outward, pin, role: str, name: str) -> list[SolidFace]:
    """A plate on the shaft so the rotation can be seen."""
    shaft, arm, normal = _basis(outward, pin)
    if normal is None:
        return []
    center = _add(_add(joint, shaft, 62.0), arm, 16.0)
    return box(center, shaft, arm, normal, 3.0, 12.0, 2.5, role, name)


def _wire(joint, direction, name: str, role: str, length: float = 28.0) -> Segment:
    end = _add(joint, direction, length)
    return Segment(name, joint[0], joint[1], end[0], end[1], role, joint[2], end[2])


def hooke_model(alpha: float, theta: float, housing: bool = False):
    """One Hooke's joint. ``alpha`` is the angle between the shaft axes.

    The input shaft lies on the x-axis. The output shaft rises in z by ``alpha``,
    so the cabinet view shows the bend. The spider is a real cross: its arms
    stay perpendicular.
    """
    joint = (0.0, 0.0, 0.0)
    outward_in = (-1.0, 0.0, 0.0)
    outward_out = (math.cos(alpha), 0.0, math.sin(alpha))
    pin = input_pin(theta)
    output_arm = spider_pin(pin, outward_out)
    if output_arm is None:
        output_arm = (0.0, 1.0, 0.0)
    faces: list[SolidFace] = []
    faces.extend(_shaft(joint, outward_in, "input", "Input shaft"))
    faces.extend(_shaft(joint, outward_out, "output", "Output shaft"))
    faces.extend(_yoke(joint, outward_in, pin, "input", "Input fork"))
    faces.extend(_yoke(joint, outward_out, output_arm, "output", "Output fork"))
    faces.extend(_spider(joint, pin, output_arm))
    faces.extend(_fin(joint, outward_in, pin, "input", "Input mark"))
    faces.extend(_fin(joint, outward_out, output_arm, "output", "Output mark"))
    if housing:
        faces.extend(cylinder(_add(joint, outward_in, 70.0), _add(joint, outward_in, 84.0), 16.0, "input", "Input flange"))
        faces.extend(cylinder(_add(joint, outward_out, 70.0), _add(joint, outward_out, 84.0), 16.0, "output", "Output flange"))
    wires = [
        _wire(joint, outward_in, "Input shaft", "spine", 78.0),
        _wire(joint, outward_out, "Output shaft", "spine", 78.0),
        _wire(joint, pin, "Input fork", "spine"),
        _wire(joint, output_arm, "Output fork", "spine"),
    ]
    pivots = [
        Pivot("Input", -78.0, 0.0, True, -8.0),
        Pivot("Spider", 0.0, 0.0, False, 0.0),
        Pivot("Output", 78.0 * outward_out[0], 78.0 * outward_out[1], True, 78.0 * outward_out[2]),
    ]
    return wires, pivots, faces, pin, output_arm


def double_hooke_model(alpha1: float, alpha2: float, fork: float, theta: float):
    """Two joints in one plane. The intermediate forks are twisted by ``fork``.

    A fork of 90° puts those two forks in the same plane, which is the
    arrangement that cancels the speed fluctuation when the bends are equal.
    """
    joint1 = (0.0, 0.0, 0.0)
    mid = (math.cos(alpha1), 0.0, math.sin(alpha1))
    length = 130.0
    joint2 = scale(mid, length)
    outward_out = (math.cos(alpha1 + alpha2), 0.0, math.sin(alpha1 + alpha2))
    outward_in = (-1.0, 0.0, 0.0)
    pin1 = input_pin(theta)
    arm1 = spider_pin(pin1, mid)
    if arm1 is None:
        arm1 = (0.0, 1.0, 0.0)
    pin2 = rotate(arm1, mid, fork - math.pi / 2.0)
    pin2 = unit(pin2) or arm1
    arm2 = spider_pin(pin2, outward_out)
    if arm2 is None:
        arm2 = (0.0, 1.0, 0.0)
    faces: list[SolidFace] = []
    faces.extend(_shaft(joint1, outward_in, "input", "Input shaft"))
    faces.extend(cylinder(_add(joint1, mid, 30.0), _add(joint2, mid, -30.0), 8.0, "coupler", "Intermediate shaft"))
    faces.extend(_shaft(joint2, outward_out, "output", "Output shaft"))
    faces.extend(_yoke(joint1, outward_in, pin1, "input", "Input fork"))
    faces.extend(_yoke(joint1, mid, arm1, "coupler", "First intermediate fork"))
    faces.extend(_yoke(joint2, scale(mid, -1.0), pin2, "coupler", "Second intermediate fork"))
    faces.extend(_yoke(joint2, outward_out, arm2, "output", "Output fork"))
    faces.extend(_spider(joint1, pin1, arm1))
    faces.extend(_spider(joint2, pin2, arm2))
    faces.extend(_fin(joint1, outward_in, pin1, "input", "Input mark"))
    faces.extend(_fin(joint2, outward_out, arm2, "output", "Output mark"))
    mid_point = scale(mid, length / 2.0)
    mid_normal = unit(_cross(mid, arm1))
    if mid_normal is not None:
        mark = _add(mid_point, arm1, 18.0)
        faces.extend(box(mark, mid, arm1, mid_normal, 3.0, 10.0, 2.5, "coupler", "Intermediate mark"))
    wires = [
        _wire(joint1, outward_in, "Input shaft", "spine", 78.0),
        Segment(
            "Intermediate shaft",
            joint1[0], joint1[1], joint2[0], joint2[1], "spine", joint1[2], joint2[2],
        ),
        _wire(joint2, outward_out, "Output shaft", "spine", 78.0),
    ]
    pivots = [
        Pivot("Input", -78.0, 0.0, True),
        Pivot("Joint 1", 0.0, 0.0, False),
        Pivot("Joint 2", joint2[0], joint2[1], False, joint2[2]),
        Pivot("Output", joint2[0] + 70.0 * outward_out[0], joint2[1] + 70.0 * outward_out[1], True, joint2[2] + 70.0 * outward_out[2]),
    ]
    return wires, pivots, faces


def oldham_model(offset: float, disc: float, theta: float, centre):
    """Two parallel shafts and the floating disc with perpendicular tongues."""
    radius = max(disc / 2.0, offset + 8.0)
    cx, cy = centre
    along = (math.cos(theta), math.sin(theta), 0.0)
    across = (-math.sin(theta), math.cos(theta), 0.0)
    vertical = (0.0, 0.0, 1.0)
    faces: list[SolidFace] = []
    faces.extend(cylinder((0.0, 0.0, -78.0), (0.0, 0.0, -16.0), 8.0, "input", "Input shaft"))
    faces.extend(cylinder((offset, 0.0, 16.0), (offset, 0.0, 78.0), 8.0, "output", "Output shaft"))
    faces.extend(cylinder((0.0, 0.0, -16.0), (0.0, 0.0, -7.0), 22.0, "input", "Input flange"))
    faces.extend(cylinder((offset, 0.0, 7.0), (offset, 0.0, 16.0), 22.0, "output", "Output flange"))
    faces.extend(cylinder((cx, cy, -4.5), (cx, cy, 4.5), radius, "coupler", "Floating disc"))
    tongue = radius * 0.82
    faces.extend(box((cx, cy, -6.5), along, across, vertical, tongue, 5.0, 2.2, "input", "Input tongue"))
    faces.extend(box((0.0, 0.0, -8.5), along, across, vertical, tongue, 5.0, 1.6, "input", "Input slot"))
    faces.extend(box((cx, cy, 6.5), across, along, vertical, tongue, 5.0, 2.2, "output", "Output tongue"))
    faces.extend(box((offset, 0.0, 8.5), across, along, vertical, tongue, 5.0, 1.6, "output", "Output slot"))
    faces.extend(box((0.0, 0.0, -78.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), vertical, 18.0, 18.0, 6.0, "ground", "Input bearing"))
    faces.extend(box((offset, 0.0, 78.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), vertical, 18.0, 18.0, 6.0, "ground", "Output bearing"))
    wires = [
        Segment("Input shaft", 0, 0, 0, 0, "spine", -78, -16),
        Segment("Output shaft", offset, 0, offset, 0, "spine", 16, 78),
        Segment("Input tongue", cx - tongue * along[0], cy - tongue * along[1], cx + tongue * along[0], cy + tongue * along[1], "spine", -6, -6),
        Segment("Output tongue", cx - tongue * across[0], cy - tongue * across[1], cx + tongue * across[0], cy + tongue * across[1], "spine", 6, 6),
    ]
    pivots = [
        Pivot("Shaft 1", 0, 0, True, -78),
        Pivot("Shaft 2", offset, 0, True, 78),
        Pivot("Disc", cx, cy, False, 0),
    ]
    return wires, pivots, faces
