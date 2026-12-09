"""Drawn schematic. Coordinates inside the model are millimetres, y upward."""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QGraphicsScene, QGraphicsView

from mechanismlab.gui.theme import ThemeColors, colors_for
from mechanismlab.kinematics.frames import FrameState


class MechanismView(QGraphicsView):
    def __init__(self) -> None:
        super().__init__()
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHints(
            self.renderHints()
            | QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
        )
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.colors = colors_for("light")
        self.pixels_per_mm = 2.2
        self._zoom = 1.0
        self.show_dimensions = True
        self.show_labels = True
        self.show_velocity = True
        self.show_acceleration = True
        self.show_trajectory = True
        self.show_axes = True
        self.solid = True
        self.highlight: str | None = None
        self._trajectory: list[tuple[float, float]] = []
        self._fitted = False
        self._paint_background()

    def set_theme(self, name: str) -> None:
        self.colors = colors_for(name)
        self._paint_background()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._paint_background()

    def _paint_background(self) -> None:
        height = max(self.height(), 400)
        gradient = QLinearGradient(0, 0, 0, height)
        if self.colors.name == "dark":
            gradient.setColorAt(0, QColor("#243140"))
            gradient.setColorAt(1, QColor("#12181F"))
        else:
            gradient.setColorAt(0, QColor("#F8F4EC"))
            gradient.setColorAt(1, QColor("#D5E3EA"))
        self.setBackgroundBrush(QBrush(gradient))

    def clear_trajectory(self) -> None:
        self._trajectory.clear()

    def wheelEvent(self, event) -> None:  # noqa: N802
        factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
        proposed = self._zoom * factor
        if 0.35 <= proposed <= 6:
            self._zoom = proposed
            self.scale(factor, factor)
        event.accept()

    def fit_content(self) -> None:
        rect = self.scene.itemsBoundingRect()
        if rect.isNull():
            return
        self.resetTransform()
        self._zoom = 1.0
        self.fitInView(rect.adjusted(-30, -30, 30, 30), Qt.AspectRatioMode.KeepAspectRatio)

    def render_frame(self, frame: FrameState) -> None:
        if frame.trace_x_mm is not None and frame.trace_y_mm is not None and frame.presentation == "model":
            point = (frame.trace_x_mm, frame.trace_y_mm)
            if not self._trajectory or self._trajectory[-1] != point:
                self._trajectory.append(point)
                if len(self._trajectory) > 1500:
                    self._trajectory = self._trajectory[-1500:]
        self.scene.clear()
        points = [(0.0, 0.0)]
        for link in frame.links:
            points.extend([(link.x1, link.y1), (link.x2, link.y2)])
        for pivot in frame.pivots:
            points.append((pivot.x, pivot.y))
        if frame.presentation == "dial":
            points.extend([(50, 50), (-50, -50)])
        span = max(max(abs(x) for x, _ in points), max(abs(y) for _, y in points), 40) + 30
        if self.show_axes:
            self._axes(span)
        if frame.presentation == "dial":
            self._circle(0, 0, 45, self.colors.axis, 1.2)
        if self.show_trajectory and len(self._trajectory) > 1:
            path = QPainterPath(self._point(*self._trajectory[0]))
            for x_mm, y_mm in self._trajectory[1:]:
                path.lineTo(self._point(x_mm, y_mm))
            item = self.scene.addPath(path, self._pen(self.colors.trajectory, 1.4))
            item.setZValue(1)
        names: dict[str, int] = {}
        for link in frame.links:
            names[link.name] = names.get(link.name, 0) + 1
        for link in frame.links:
            color = {
                "input": self.colors.input_link,
                "output": self.colors.output_link,
                "coupler": self.colors.coupler,
                "ground": self.colors.ground,
            }.get(link.role, self.colors.input_link)
            width = 4.5 if self.highlight == link.name else 2.6
            if link.role == "guide":
                pen = self._pen(self.colors.accent, 1.3)
                pen.setStyle(Qt.PenStyle.DashLine)
                self.scene.addLine(
                    *self._xy(link.x1, link.y1),
                    *self._xy(link.x2, link.y2),
                    pen,
                ).setZValue(2)
            elif self.solid:
                self._bar(link.x1, link.y1, link.x2, link.y2, color, highlighted=self.highlight == link.name)
            else:
                self.scene.addLine(
                    *self._xy(link.x1, link.y1),
                    *self._xy(link.x2, link.y2),
                    self._pen(color, width),
                ).setZValue(2)
            length = math.hypot(link.x2 - link.x1, link.y2 - link.y1)
            if self.show_dimensions and names[link.name] == 1 and length >= 12 and link.name != "needle":
                dx, dy = link.x2 - link.x1, link.y2 - link.y1
                normal = math.hypot(dx, dy) or 1.0
                self._text(
                    f"{length:.0f} mm",
                    (link.x1 + link.x2) / 2 - 8 * dy / normal,
                    (link.y1 + link.y2) / 2 + 8 * dx / normal,
                )
        self._angle_arc(frame)
        for pivot in frame.pivots:
            self._pivot(pivot.x, pivot.y, pivot.fixed, pivot.name)
        vectors = []
        for vector in frame.vectors:
            if vector.kind == "velocity" and self.show_velocity:
                vectors.append(vector)
            if vector.kind == "acceleration" and self.show_acceleration:
                vectors.append(vector)
        longest = max((math.hypot(v.vx, v.vy) for v in vectors), default=0)
        for vector in vectors:
            magnitude = math.hypot(vector.vx, vector.vy)
            if magnitude < 1e-6 or longest <= 0:
                continue
            display = 36.0 * magnitude / longest
            scale = display / magnitude
            color = self.colors.velocity if vector.kind == "velocity" else self.colors.acceleration
            self._arrow(vector.x, vector.y, vector.x + vector.vx * scale, vector.y + vector.vy * scale, color)
            unit = "mm/s" if vector.kind == "velocity" else "mm/s²"
            self._text(f"{vector.name} {magnitude:.1f} {unit}", vector.x + vector.vx * scale, vector.y + vector.vy * scale)
        if not self._fitted:
            self.fit_content()
            self._fitted = True

    def _axes(self, span: float) -> None:
        pen = self._pen(self.colors.axis, 1.0)
        self.scene.addLine(*self._xy(-span, 0), *self._xy(span, 0), pen)
        self.scene.addLine(*self._xy(0, -span), *self._xy(0, span), pen)
        self._text("x", span - 8, 6)
        self._text("y", 6, span - 8)

    def _angle_arc(self, frame: FrameState) -> None:
        if not self.show_dimensions or not frame.links:
            return
        radius = 16
        path = QPainterPath()
        steps = 28
        sweep = frame.theta_rad
        for step in range(steps + 1):
            angle = sweep * step / steps
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            point = self._point(x, y)
            if step == 0:
                path.moveTo(point)
            else:
                path.lineTo(point)
        self.scene.addPath(path, self._pen(self.colors.accent, 1.4))
        degrees = math.degrees(frame.theta_rad) % 360
        self._text(f"θ {degrees:.1f}°", radius + 4, 8)

    def _pivot(self, x_mm: float, y_mm: float, fixed: bool, name: str) -> None:
        radius = 4.5
        lift = 8.0 if self.solid else 0.0
        if fixed:
            self._circle(x_mm, y_mm, radius, self.colors.pivot, 1.6, fill=self.colors.scene, z_mm=lift)
            self._ground(x_mm, y_mm - radius)
        else:
            self._circle(x_mm, y_mm, radius, self.colors.moving, 1.6, fill=self.colors.moving, z_mm=lift)
        if self.show_labels and name:
            self._text(name, x_mm + 6, y_mm + 6)

    def _ground(self, x_mm: float, y_mm: float) -> None:
        span = 10
        self.scene.addLine(*self._xy(x_mm - span, y_mm), *self._xy(x_mm + span, y_mm), self._pen(self.colors.ground, 1.4))
        for offset in (-6, 0, 6):
            self.scene.addLine(
                *self._xy(x_mm + offset, y_mm),
                *self._xy(x_mm + offset - 4, y_mm - 6),
                self._pen(self.colors.ground, 1.2),
            )

    def _bar(self, x1: float, y1: float, x2: float, y2: float, color: str, highlighted: bool) -> None:
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length
        half = 7.0 if highlighted else min(5.5, max(1.6, length * 0.22))
        height = 8.0

        def corner(x: float, y: float, side: float, z: float) -> QPointF:
            return self._point(x + side * half * nx, y + side * half * ny, z)

        shadow = [corner(x1, y1, -1, 0), corner(x2, y2, -1, 0), corner(x2, y2, 1, 0), corner(x1, y1, 1, 0)]
        side = [corner(x1, y1, 1, 0), corner(x2, y2, 1, 0), corner(x2, y2, 1, height), corner(x1, y1, 1, height)]
        top = [corner(x1, y1, -1, height), corner(x2, y2, -1, height), corner(x2, y2, 1, height), corner(x1, y1, 1, height)]
        self.scene.addPolygon(QPolygonF(shadow), QPen(Qt.PenStyle.NoPen), QBrush(QColor(20, 32, 40, 36))).setZValue(1)
        side_color = QColor(color).darker(132)
        self.scene.addPolygon(QPolygonF(side), QPen(Qt.PenStyle.NoPen), QBrush(side_color)).setZValue(2)
        top_color = QColor(color).lighter(112)
        self.scene.addPolygon(QPolygonF(top), self._pen(color, 1.05), QBrush(top_color)).setZValue(3)

    def _arrow(self, x1: float, y1: float, x2: float, y2: float, color: str) -> None:
        lift = 9.0 if self.solid else 0.0
        self.scene.addLine(*self._xy(x1, y1, lift), *self._xy(x2, y2, lift), self._pen(color, 1.8)).setZValue(3)
        angle = math.atan2(y2 - y1, x2 - x1)
        length = 4.5
        points = QPolygonF(
            [
                self._point(x2, y2, lift),
                self._point(
                    x2 - length * math.cos(angle - 0.4),
                    y2 - length * math.sin(angle - 0.4),
                    lift,
                ),
                self._point(
                    x2 - length * math.cos(angle + 0.4),
                    y2 - length * math.sin(angle + 0.4),
                    lift,
                ),
            ]
        )
        self.scene.addPolygon(points, self._pen(color, 1.0), QBrush(QColor(color))).setZValue(3)

    def _circle(self, x_mm: float, y_mm: float, radius_mm: float, color: str, width: float, fill: str | None = None, z_mm: float = 0.0) -> None:
        diameter = radius_mm * 2 * self.pixels_per_mm
        brush = QBrush(QColor(fill)) if fill else QBrush(Qt.BrushStyle.NoBrush)
        self.scene.addEllipse(
            *self._xy(x_mm - radius_mm, y_mm + radius_mm, z_mm),
            diameter,
            diameter,
            self._pen(color, width),
            brush,
        ).setZValue(4)

    def _text(self, text: str, x_mm: float, y_mm: float) -> None:
        if not self.show_labels and not text[:1].isdigit() and "mm" not in text and "θ" not in text and "/" not in text:
            return
        item = self.scene.addText(text, QFont("Segoe UI", 8))
        item.setDefaultTextColor(QColor(self.colors.ink))
        item.setPos(self._point(x_mm, y_mm))
        item.setFlag(item.GraphicsItemFlag.ItemIgnoresTransformations, True)
        item.setZValue(5)

    def _xy(self, x_mm: float, y_mm: float, z_mm: float = 0.0) -> tuple[float, float]:
        point = self._point(x_mm, y_mm, z_mm)
        return point.x(), point.y()

    def _point(self, x_mm: float, y_mm: float, z_mm: float = 0.0) -> QPointF:
        if self.solid:
            x_mm = x_mm + 0.46 * z_mm
            y_mm = y_mm + 0.30 * z_mm
        return QPointF(x_mm * self.pixels_per_mm, -y_mm * self.pixels_per_mm)

    def _pen(self, color: str, width: float) -> QPen:
        pen = QPen(QColor(color), width)
        pen.setCosmetic(True)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        return pen
