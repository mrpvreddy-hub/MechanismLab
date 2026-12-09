"""One workspace for every syllabus topic and for the pipeline check."""

from __future__ import annotations

import math
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from mechanismlab.animation import Playback
from mechanismlab.core.exceptions import MechanismLabError
from mechanismlab.core.formatting import wrap_degrees
from mechanismlab.core.paths import EXPORT_DIR
from mechanismlab.data.repository import ParameterRecord, Repository
from mechanismlab.kinematics.checks import derived_solutions
from mechanismlab.kinematics.frames import FrameState, Pivot, ScalarReadout, Segment
from mechanismlab.kinematics.input_motion import (
    input_omega,
    input_solution,
    prescribed_motion,
    revolution_period,
)
from mechanismlab.kinematics.verification import VerificationCrank
from mechanismlab.models.registry import model_for
from mechanismlab.gui.widgets.display_options import DisplayOptions
from mechanismlab.gui.widgets.graph_panel import GraphPanel
from mechanismlab.gui.widgets.learning_panel import LearningPanel
from mechanismlab.gui.widgets.mechanism_view import MechanismView
from mechanismlab.gui.widgets.parameter_panel import ParameterPanel
from mechanismlab.gui.widgets.playback_bar import PlaybackBar
from mechanismlab.gui.widgets.results_panel import ResultsPanel
from mechanismlab.plotting.series import build_series, sample_times
from mechanismlab.plotting import write_csv, write_figure_png


class WorkspacePage(QWidget):
    def __init__(self, repo: Repository, host) -> None:
        super().__init__()
        self.repo = repo
        self.host = host
        self.playback = Playback()
        self.model = None
        self.mechanism = None
        self.params: dict[str, float] = {}
        self.rotation_sign = 1
        self.series = None
        self._highlights: list[str] = []
        self._highlight_at = 0
        self._pipeline = False

        root = QVBoxLayout(self)
        self.heading = QLabel("Workspace")
        self.heading.setObjectName("pageTitle")
        self.banner = QLabel()
        self.banner.setWordWrap(True)
        self.banner.setObjectName("banner")
        self.banner.setMaximumHeight(72)
        root.addWidget(self.heading)
        root.addWidget(self.banner)

        split = QSplitter(Qt.Orientation.Horizontal)
        split.setChildrenCollapsible(False)
        centre = QWidget()
        centre_layout = QVBoxLayout(centre)
        centre_layout.setContentsMargins(0, 0, 0, 0)
        centre_layout.setSpacing(6)
        self.view = MechanismView()
        self.view.setMinimumHeight(180)
        self.playback_bar = PlaybackBar()
        centre_layout.addWidget(self.view, 1)
        centre_layout.addWidget(self.playback_bar)
        split.addWidget(centre)

        side_scroll = QScrollArea()
        side_scroll.setWidgetResizable(True)
        side_scroll.setFrameShape(QFrame.Shape.NoFrame)
        side_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        side_scroll.setMinimumWidth(280)
        side_scroll.setMaximumWidth(380)
        side_host = QWidget()
        side_layout = QVBoxLayout(side_host)
        side_layout.setContentsMargins(4, 0, 4, 8)
        side_layout.addWidget(QLabel("Parameters"))
        self.parameters = ParameterPanel()
        self.parameters.setMinimumHeight(150)
        self.parameters.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        side_layout.addWidget(self.parameters)
        side_layout.addWidget(QLabel("Display"))
        self.display = DisplayOptions()
        self.display.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        side_layout.addWidget(self.display)
        side_scroll.setWidget(side_host)
        split.addWidget(side_scroll)
        split.setStretchFactor(0, 4)
        split.setStretchFactor(1, 0)
        split.setSizes([860, 300])

        vertical = QSplitter(Qt.Orientation.Vertical)
        vertical.setChildrenCollapsible(False)
        vertical.addWidget(split)
        self.tabs = QTabWidget()
        self.tabs.setMinimumHeight(340)
        self.results = ResultsPanel()
        self.graphs = GraphPanel()
        self.learning = LearningPanel()
        self.tabs.addTab(self.results, "Results")
        self.tabs.addTab(self.graphs, "Graphs")
        self.tabs.addTab(self.learning, "Learning")
        vertical.addWidget(self.tabs)
        vertical.setStretchFactor(0, 2)
        vertical.setStretchFactor(1, 3)
        vertical.setSizes([340, 400])
        self._vertical = vertical
        root.addWidget(vertical, 1)

        self._wire()
        self.timer = QTimer(self)
        self.timer.setInterval(33)
        self.timer.timeout.connect(self._tick)
        QShortcut(QKeySequence("Space"), self, self._toggle_play)
        QShortcut(QKeySequence(Qt.Key.Key_Right), self, self._step_forward)
        QShortcut(QKeySequence(Qt.Key.Key_Left), self, self._step_back)

    def showEvent(self, event) -> None:  # noqa: N802
        self.timer.start()
        super().showEvent(event)
        self._give_the_graph_room()

    def _give_the_graph_room(self) -> None:
        """Keep the results, graph and learning pane tall enough to read."""
        total = self._vertical.height()
        if total < 400:
            return
        lower = max(340, int(total * 0.48))
        upper = max(260, total - lower)
        self._vertical.setSizes([upper, lower])

    def hideEvent(self, event) -> None:  # noqa: N802
        self.timer.stop()
        super().hideEvent(event)

    def apply_theme(self, name: str) -> None:
        self.view.set_theme(name)
        self.graphs.set_theme(name)
        self.display.equations.setVisible(self.host.faculty)
        if not self.host.faculty:
            self.learning.set_equations_hidden(False)

    def open_mechanism(self, code: str) -> None:
        self._pipeline = False
        self.mechanism = self.repo.mechanism(code)
        records = self.repo.parameters(self.mechanism.id)
        self.params = {record.key: record.value for record in records}
        self.model = model_for(code, self.params)
        self.parameters.set_parameters(records)
        self.learning.set_learning(self.mechanism.learning)
        self.heading.setText(f"{self.mechanism.unit_title}  ·  {self.mechanism.name}")
        if self.model is None:
            self.banner.setText(
                f"{self.mechanism.name}. The linkage drawing is not ready yet. "
                "The needle is the prescribed input angle. "
                "Results below are the checks that already have tests."
            )
        else:
            self.banner.setText(
                f"{self.mechanism.name}. The figure is drawn from the kinematic model, "
                "and the graphs sample that same model."
            )
        self.repo.remember_visit(code, self.mechanism.name, self.mechanism.id)
        self._restart_clock()

    def open_pipeline(self) -> None:
        self._pipeline = True
        self.mechanism = None
        self.params = {"crank_mm": 80.0, "omega_rad_s": 2.0, "theta0_deg": 0.0}
        self.model = VerificationCrank(self.params)
        self.parameters.set_parameters(
            [
                ParameterRecord(0, 0, "crank_mm", "Crank radius", "mm", 80, 80, 20, 200, 1, "Radius of the verified crank.", False),
                ParameterRecord(0, 0, "omega_rad_s", "Angular velocity", "rad/s", 2, 2, 0.2, 20, 0.1, "Constant input speed.", False),
                ParameterRecord(0, 0, "theta0_deg", "Initial angle", "deg", 0, 0, 0, 360, 1, "Angle at t = 0.", False),
            ]
        )
        self.learning.set_learning(
            {
                "introduction": "This rotating crank is the laboratory's pipeline check. A point at radius r on a link with constant angular velocity ω has speed rω and centripetal acceleration rω².",
                "objective": "Confirm that the animation, the numerical panel and the graphs all come from the same coordinates.",
                "construction": "A fixed pivot O and a crank OA. The path of A is a circle.",
                "working_principle": "θ = θ0 + Ω t. Position, velocity and acceleration are the standard circular-motion expressions.",
                "links_and_joints": "One rigid link and one fixed turning pair.",
                "degree_of_freedom": "One prescribed rotation.",
                "governing_equations": "x = r cos θ, y = r sin θ, v = rω, a_n = rω², a_t = 0.",
                "applications": "Checking the software before a mechanism model is trusted.",
                "advantages": "The result is known before the program runs, so a wrong vector is obvious.",
                "limitations": "A single rotating link does not exercise closure, Coriolis acceleration or gear teeth.",
                "engineering_observations": "The arrow lengths on screen are scaled so they fit the view. The numbers in the panel and the CSV file are the true components.",
                "numerical_example": "At θ = 0 with r = 80 mm and ω = 2 rad/s, A is at (80, 0) mm, velocity is (0, 160) mm/s and acceleration is (−320, 0) mm/s².",
                "practical_experiment": "Step to t = 0, read the panel, and compare it with the sentence above. Export the CSV and check a second row.",
            }
        )
        self.heading.setText("Animation pipeline check")
        self.banner.setText(
            "Verified circular motion. This check is not one of the mechanism topics."
        )
        self.repo.remember_visit("pipeline-check", "Animation pipeline check", None)
        self._restart_clock()

    def _restart_clock(self) -> None:
        self.playback.stop()
        self.view.clear_trajectory()
        self.view._fitted = False
        self._rebuild_series()
        self._refresh()

    def _wire(self) -> None:
        bar = self.playback_bar
        bar.play_clicked.connect(self.playback.play)
        bar.pause_clicked.connect(self.playback.pause)
        bar.stop_clicked.connect(self._stop)
        bar.reset_clicked.connect(self._reset)
        bar.step_forward_clicked.connect(self._step_forward)
        bar.step_back_clicked.connect(self._step_back)
        bar.speed_changed.connect(self.playback.set_speed)
        bar.timestep_changed.connect(self._set_step)
        bar.mode_changed.connect(self.playback.set_mode)
        bar.rotation_changed.connect(self._set_rotation)
        bar.play_direction_changed.connect(self._set_play_direction)
        bar.scrubbed.connect(self._scrub)
        self.parameters.changed.connect(self._parameter_changed)
        self.display.changed.connect(self._display_changed)
        self.display.fit.clicked.connect(self.view.fit_content)
        self.display.shot.clicked.connect(self._screenshot)
        self.display.fullscreen.clicked.connect(self.host.toggle_fullscreen)
        self.display.highlight.clicked.connect(self._highlight)
        self.graphs.export_png.clicked.connect(self._export_png)
        self.graphs.export_csv.clicked.connect(self._export_csv)
        speed = float(self.repo.setting("animation_speed", "1") or 1)
        self.playback.set_speed(speed)
        self.playback_bar.speed.setValue(int(speed * 100))

    def _toggle_play(self) -> None:
        if self.playback.playing:
            self.playback.pause()
        else:
            self.playback.play()

    def _stop(self) -> None:
        self.playback.stop()
        self.view.clear_trajectory()
        self._refresh()

    def _reset(self) -> None:
        if self.mechanism is not None:
            self.repo.reset_parameters(self.mechanism.id)
            records = self.repo.parameters(self.mechanism.id)
            self.params = {record.key: record.value for record in records}
            self.parameters.set_values(self.params)
            if self.model is not None:
                self.model.params = self.params
        else:
            self.params = {"crank_mm": 80.0, "omega_rad_s": 2.0, "theta0_deg": 0.0}
            self.model = VerificationCrank(self.params)
            self.parameters.set_values(self.params)
        self.playback.stop()
        self.view.clear_trajectory()
        self._rebuild_series()
        self._refresh()
        self.host.status("Parameters restored to their stored defaults.")

    def _step_forward(self) -> None:
        self.playback.step_forward()
        self._refresh()

    def _step_back(self) -> None:
        self.playback.step_back()
        self._refresh()

    def _set_step(self, value: float) -> None:
        self.playback.set_step(value)
        self._rebuild_series()
        self._refresh()

    def _set_rotation(self, sign: int) -> None:
        self.rotation_sign = sign
        self.view.clear_trajectory()
        self._rebuild_series()
        self._refresh()

    def _set_play_direction(self, direction: int) -> None:
        self.playback.play_direction = direction

    def _scrub(self, fraction: float) -> None:
        self.playback.pause()
        self.playback.set_fraction(fraction)
        self._refresh()

    def _parameter_changed(self, key: str, value: float) -> None:
        try:
            if self.mechanism is not None:
                self.repo.update_parameter(self.mechanism.id, key, value)
            self.params[key] = value
            if self.model is not None:
                self.model.params = dict(self.params)
        except MechanismLabError as exc:
            QMessageBox.warning(self, "Parameter", str(exc))
            return
        self.view.clear_trajectory()
        self._rebuild_series()
        self._refresh()

    def _display_changed(self) -> None:
        self.view.solid = self.display.solid.isChecked()
        self.view.show_dimensions = self.display.dimensions.isChecked()
        self.view.show_labels = self.display.labels.isChecked()
        self.view.show_velocity = self.display.velocity.isChecked()
        self.view.show_acceleration = self.display.acceleration.isChecked()
        self.view.show_trajectory = self.display.trajectory.isChecked()
        self.view.show_axes = self.display.axes.isChecked()
        self.view.pixels_per_mm = self.display.pixels_per_mm()
        self.view._fitted = False
        hidden = self.display.equations.isChecked() and self.host.faculty
        self.learning.set_equations_hidden(hidden)
        self._refresh()

    def _highlight(self) -> None:
        if not self._highlights:
            self.host.status("This view has no named links to highlight yet.")
            return
        self._highlight_at = (self._highlight_at + 1) % len(self._highlights)
        self.view.highlight = self._highlights[self._highlight_at]
        self.host.status(f"Highlighted {self.view.highlight}.")
        self._refresh()

    def _tick(self) -> None:
        self.playback.advance_wall(0.033)
        if self.playback.playing:
            self._refresh()

    def _refresh(self) -> None:
        try:
            omega, source = input_omega(self.params)
        except MechanismLabError as exc:
            self.banner.setText(str(exc))
            return
        theta0 = float(self.params.get("theta0_deg", 0.0))
        self.playback.set_period(revolution_period(omega))
        theta, signed, alpha = prescribed_motion(theta0, omega, self.rotation_sign, self.playback.time_s)
        if self.model is not None:
            frame = self.model.evaluate(self.playback.time_s, theta0, omega, self.rotation_sign)
        else:
            frame = self._dial(theta, signed, alpha)
        self._highlights = [link.name for link in frame.links]
        if self._highlights:
            self._highlight_at %= len(self._highlights)
            self.view.highlight = self._highlights[self._highlight_at]
        else:
            self.view.highlight = None
        self.view.render_frame(frame)
        scalars = [
            ScalarReadout("time", "Time", self.playback.time_s, "s", 3),
            ScalarReadout("theta", "Input position", wrap_degrees(math.degrees(theta)), "deg", 2),
            ScalarReadout("omega", "Input angular velocity", signed, "rad/s", 4),
            ScalarReadout("alpha", "Input angular acceleration", alpha, "rad/s²", 4),
        ]
        scalars.extend(frame.scalars)
        self.results.show_scalars(scalars)
        solutions = [input_solution(theta0, omega, self.rotation_sign, self.playback.time_s, source)]
        if self.mechanism is not None:
            try:
                solutions.extend(derived_solutions(self.mechanism.category, self.params))
            except MechanismLabError as exc:
                self.banner.setText(str(exc))
        self.results.show_solutions(solutions)
        if frame.message:
            self.banner.setText(frame.message)
        self.playback_bar.set_fraction(self.playback.fraction(), self.playback.time_s)
        if self.series is not None and self.tabs.currentWidget() is self.graphs:
            shown = frame.theta_rad
            cursor_x = self.playback.time_s if self.graphs.kind.endswith("time") else wrap_degrees(math.degrees(shown))
            self.graphs.set_cursor(cursor_x)

    def _dial(self, theta: float, omega: float, alpha: float) -> FrameState:
        radius = 45.0
        return FrameState(
            time_s=self.playback.time_s,
            theta_rad=theta,
            omega_rad_s=omega,
            alpha_rad_s2=alpha,
            message="Prescribed input",
            presentation="dial",
            links=[Segment("needle", 0.0, 0.0, radius * math.cos(theta), radius * math.sin(theta), "input")],
            pivots=[Pivot("O", 0.0, 0.0, True)],
        )

    def _rebuild_series(self) -> None:
        try:
            omega, _source = input_omega(self.params)
            theta0 = float(self.params.get("theta0_deg", 0.0))
            times = sample_times(0.0, revolution_period(omega), self.playback.step_s)
            evaluate = None
            if self.model is not None:
                evaluate = lambda time: self.model.evaluate(time, theta0, omega, self.rotation_sign)
            self.series = build_series(times, theta0, omega, self.rotation_sign, evaluate)
            self.graphs.set_series(self.series)
        except MechanismLabError as exc:
            self.series = None
            self.graphs.set_series(None)
            self.host.status(str(exc))

    def _screenshot(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Save screenshot", str(EXPORT_DIR / "mechanismlab-view.png"), "PNG (*.png)")
        if path:
            self.view.grab().save(path, "PNG")
            self.host.status(f"Screenshot saved to {path}")

    def _export_png(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export graph", str(EXPORT_DIR / "mechanismlab-graph.png"), "PNG (*.png)")
        if path:
            write_figure_png(Path(path), self.graphs.figure)
            self.host.status(f"Graph saved to {path}")

    def _export_csv(self) -> None:
        if not self.series:
            QMessageBox.information(self, "Export", "There is no series to export.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export data", str(EXPORT_DIR / "mechanismlab-series.csv"), "CSV (*.csv)")
        if path:
            note = self.heading.text()
            write_csv(Path(path), self.series, note)
            self.host.status(f"Series saved to {path}")
