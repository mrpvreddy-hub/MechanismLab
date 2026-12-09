"""Small solid shapes for spatial mechanisms, stored as faces in millimetres."""

from __future__ import annotations

import math

from mechanismlab.kinematics.frames import SolidFace


def _add(point, direction, scale: float = 1.0):
    return tuple(point[i] + scale * direction[i] for i in range(3))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(vector):
    length = math.sqrt(_dot(vector, vector))
    if length < 1e-9:
        return None
    return tuple(component / length for component in vector)


def scale(vector, factor: float):
    return tuple(component * factor for component in vector)


def cylinder(start, end, radius: float, role: str, name: str, count: int = 14) -> list[SolidFace]:
    axis = unit(_add(end, start, -1.0))
    if axis is None or radius <= 0:
        return []
    reference = (0.0, 0.0, 1.0) if abs(axis[2]) < 0.85 else (0.0, 1.0, 0.0)
    side = unit(_cross(axis, reference))
    if side is None:
        return []
    other = unit(_cross(axis, side))
    ring_start = []
    ring_end = []
    for index in range(count):
        angle = 2.0 * math.pi * index / count
        offset = _add(scale(side, radius * math.cos(angle)), scale(other, radius * math.sin(angle)))
        ring_start.append(_add(start, offset))
        ring_end.append(_add(end, offset))
    faces = [
        SolidFace(name, tuple(ring_start), role),
        SolidFace(name, tuple(reversed(ring_end)), role),
    ]
    for index in range(count):
        nxt = (index + 1) % count
        faces.append(
            SolidFace(
                name,
                (ring_start[index], ring_start[nxt], ring_end[nxt], ring_end[index]),
                role,
            )
        )
    return faces


def box(center, ax, ay, az, hx: float, hy: float, hz: float, role: str, name: str) -> list[SolidFace]:
    corners = [None] * 8
    for ix, sx in enumerate((-1.0, 1.0)):
        for iy, sy in enumerate((-1.0, 1.0)):
            for iz, sz in enumerate((-1.0, 1.0)):
                point = center
                point = _add(point, ax, sx * hx)
                point = _add(point, ay, sy * hy)
                point = _add(point, az, sz * hz)
                corners[ix + 2 * iy + 4 * iz] = point
    quads = (
        (0, 2, 6, 4),
        (1, 5, 7, 3),
        (0, 1, 3, 2),
        (4, 6, 7, 5),
        (0, 4, 5, 1),
        (2, 3, 7, 6),
    )
    return [SolidFace(name, tuple(corners[index] for index in quad), role) for quad in quads]
