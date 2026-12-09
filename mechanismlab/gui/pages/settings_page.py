"""Preferences and the offline help text."""

from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from mechanismlab import __version__
from mechanismlab.core.constants import AUTHOR, COLLEGE, COURSE_CODE, COURSE_TITLE, TEXTBOOKS
from mechanismlab.core.paths import DB_PATH, EXPORT_DIR
from mechanismlab.data.repository import Repository


class SettingsPage(QWidget):
    def __init__(self, repo: Repository, host) -> None:
        super().__init__()
        self.repo = repo
        self.host = host
        layout = QVBoxLayout(self)
        title = QLabel("Settings and help")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        form = QFormLayout()
        self.theme = QComboBox()
        self.theme.addItem("Light", "light")
        self.theme.addItem("Dark", "dark")
        self.role = QComboBox()
        self.role.addItem("Student", "student")
        self.role.addItem("Faculty", "faculty")
        self.name = QLineEdit()
        self.speed = QDoubleSpinBox()
        self.speed.setRange(0.25, 3.0)
        self.speed.setSingleStep(0.25)
        form.addRow("Theme", self.theme)
        form.addRow("Role", self.role)
        form.addRow("Name on reports", self.name)
        form.addRow("Default animation speed", self.speed)
        layout.addLayout(form)
        save = QPushButton("Save settings")
        save.clicked.connect(self._save)
        layout.addWidget(save)
        open_exports = QPushButton("Open the exports folder")
        open_exports.clicked.connect(self._open_exports)
        layout.addWidget(open_exports)
        self.help = QTextBrowser()
        self.help.setOpenExternalLinks(False)
        self.help.setHtml(self._help_html())
        layout.addWidget(self.help, 1)
        self.load()

    def load(self) -> None:
        theme = self.repo.setting("theme", "light")
        role = self.repo.setting("user_role", "student")
        self.theme.setCurrentIndex(0 if theme == "light" else 1)
        self.role.setCurrentIndex(0 if role == "student" else 1)
        self.name.setText(self.repo.setting("student_name", "Student") or "Student")
        self.speed.setValue(float(self.repo.setting("animation_speed", "1") or 1))

    def _save(self) -> None:
        self.repo.set_setting("theme", str(self.theme.currentData()))
        self.repo.set_setting("user_role", str(self.role.currentData()))
        self.repo.set_setting("student_name", self.name.text().strip() or "Student")
        self.repo.set_setting("animation_speed", str(self.speed.value()))
        self.host.apply_saved_settings()
        self.host.status("Settings saved on this computer.")

    def _open_exports(self) -> None:
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        import os

        os.startfile(EXPORT_DIR)  # noqa: S606 - the user's own export folder

    def _help_html(self) -> str:
        books = "".join(f"<li>{book}</li>" for book in TEXTBOOKS)
        return f"""
        <h2>MechanismLab {__version__}</h2>
        <p>Developed by {AUTHOR}, {COLLEGE}. {COURSE_CODE} {COURSE_TITLE}. The program does not use a network.
        The database is {DB_PATH}.</p>
        <h3>How to use the workspace</h3>
        <ul>
        <li>Choose a unit, then double-click a topic.</li>
        <li>Play, pause, stop and reset sit under the drawing. Space toggles play. Left and right arrows step.</li>
        <li>CCW and CW set the sense of the input. Time reverse plays the clock backwards.</li>
        <li>Loop repeats one revolution. Single cycle stops at the end. Continuous keeps going.</li>
        <li>Solid 3D view draws each link as a bar. Turn it off for the flat schematic.</li>
        <li>Steering topics are a left turn seen from above. The left wheel is the inner wheel and turns more than the right wheel. Dashed lines are the wheel axes.</li>
        <li>Drag the view to pan and use the wheel to zoom. Fit view restores the frame.</li>
        <li>Graphs are computed for one revolution at the chosen time step. The animation speed does not change them.</li>
        <li>Export PNG and CSV from the graph tab. Save screenshot saves the drawing.</li>
        </ul>
        <h3>What is calculated</h3>
        <p>Units I to V are drawn from the kinematic model, including Hart's inversor and Klein's acceleration chord.
        The quiz scores the five course outcomes on this computer. A PDF report includes the drawing, the displacement graph, the equations and the saved observation.
        Faculty mode reveals a switch that hides the equation section during a demonstration.
        The iPad page is ipad/MechanismLab.html. Open it in Safari and use Share, then Add to Home Screen.
        It shows the steering gears. The quiz and the PDF reports stay in this Windows program.</p>
        <h3>Textbooks named in the syllabus</h3>
        <ul>{books}</ul>
        """
