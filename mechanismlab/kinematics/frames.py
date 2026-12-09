"""Drawable mechanism state produced by a kinematic model."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Segment:
    name: str
    x1: float
    y1: float
    x2: float
    y2: float
    role: str = "coupler"
    z1: float = 0.0
    z2: float = 0.0


@dataclass
class Pivot:
    name: str
    x: float
    y: float
    fixed: bool = False
    z: float = 0.0


@dataclass
class SolidFace:
    """One face of a solid, in millimetres. The view projects x, y and z."""

    name: str
    points: tuple[tuple[float, float, float], ...]
    role: str = "coupler"


@dataclass
class VectorMark:
    """A vector with true components. The view scales its length for display."""

    name: str
    x: float
    y: float
    vx: float
    vy: float
    kind: str  # "velocity" or "acceleration"


@dataclass
class ScalarReadout:
    key: str
    label: str
    value: float | None
    unit: str
    digits: int = 3


@dataclass
class FrameState:
    """One instant of a model, in millimetres and seconds."""

    time_s: float
    theta_rad: float
    omega_rad_s: float
    alpha_rad_s2: float
    message: str
    presentation: str = "model"  # "model" or "dial"
    links: list[Segment] = field(default_factory=list)
    pivots: list[Pivot] = field(default_factory=list)
    solids: list[SolidFace] = field(default_factory=list)
    theta_at: tuple[float, float] | None = None
    draw_theta: bool = True
    vectors: list[VectorMark] = field(default_factory=list)
    scalars: list[ScalarReadout] = field(default_factory=list)
    trace_x_mm: float | None = None
    trace_y_mm: float | None = None
    x_mm: float | None = None
    y_mm: float | None = None
    vx_mm_s: float | None = None
    vy_mm_s: float | None = None
    ax_mm_s2: float | None = None
    ay_mm_s2: float | None = None
    speed_mm_s: float | None = None
    accel_mm_s2: float | None = None
    valid: bool = True
