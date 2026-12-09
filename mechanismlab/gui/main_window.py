"""Main window: navigation and the pages it owns."""

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QCloseEvent, QGuiApplication
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from mechanismlab import __version__
from mechanismlab.core.constants import APP_SHORT, APP_TITLE, AUTHOR, COLLEGE, COURSE_CODE
from mechanismlab.data.repository import Repository
from mechanismlab.gui.pages.assessment_page import AssessmentPage
from mechanismlab.gui.pages.calculations_page import CalculationsPage
from mechanismlab.gui.pages.dashboard import DashboardPage
from mechanismlab.gui.pages.experiments_page import ExperimentsPage
from mechanismlab.gui.pages.reports_page import ReportsPage
from mechanismlab.gui.pages.settings_page import SettingsPage
from mechanismlab.gui.pages.unit_page import UnitPage
from mechanismlab.gui.pages.workspace import WorkspacePage
from mechanismlab.gui.theme import load_stylesheet


NAV = [
    ("dashboard", "Dashboard"),
    ("U1", "Unit I  ·  Fundamentals"),
    ("U2", "Unit II  ·  Straight-line motion"),
    ("U3", "Unit III  ·  Analysis and steering"),
    ("U4", "Unit IV  ·  Cams"),
    ("U5", "Unit V  ·  Gears"),
    ("experiments", "Virtual experiments"),
    ("calculations", "Engineering calculations"),
    ("assessment", "Assessment and quiz"),
    ("reports", "Experiment reports"),
    ("settings", "Settings and help"),
]


class MainWindow(QMainWindow):
    def __init__(self, repo: Repository) -> None:
        super().__init__()
        self.repo = repo
        self.faculty = repo.setting("user_role", "student") == "faculty"
        self.theme_name = repo.setting("theme", "light") or "light"
        self.setWindowTitle(f"{APP_TITLE}  ·  Developed by {AUTHOR}, {COLLEGE}")
        self.setMinimumSize(1180, 760)
        self.resize(1440, 900)
        self.statusBar()

        shell = QWidget()
        row = QHBoxLayout(shell)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        nav = QFrame()
        nav.setObjectName("nav")
        nav.setFixedWidth(250)
        nav_layout = QVBoxLayout(nav)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        brand = QLabel(f"{APP_SHORT}\n{COURSE_CODE}")
        brand.setObjectName("brand")
        nav_layout.addWidget(brand)
        scroller = QScrollArea()
        scroller.setWidgetResizable(True)
        scroller.setFrameShape(QFrame.Shape.NoFrame)
        scroller.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        menu = QWidget()
        menu.setObjectName("navMenu")
        menu_layout = QVBoxLayout(menu)
        menu_layout.setContentsMargins(0, 0, 0, 0)
        menu_layout.setSpacing(0)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.nav_buttons = {}
        for key, label in NAV:
            button = QPushButton(label)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setMinimumHeight(36)
            button.clicked.connect(lambda _checked=False, page=key: self.show_page(page))
            self.group.addButton(button)
            self.nav_buttons[key] = button
            menu_layout.addWidget(button)
        menu_layout.addStretch(1)
        scroller.setWidget(menu)
        scroller.viewport().setAutoFillBackground(False)
        menu.setAutoFillBackground(False)
        nav_layout.addWidget(scroller, 1)
        offline = QLabel(f"Developed by {AUTHOR}\n{COLLEGE}\nOffline  ·  v{__version__}")
        offline.setObjectName("navFoot")
        nav_layout.addWidget(offline)
        row.addWidget(nav)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(16, 12, 16, 12)
        header = QHBoxLayout()
        self.role_label = QLabel()
        self.role_label.setObjectName("roleBadge")
        header.addStretch(1)
        header.addWidget(self.role_label)
        content_layout.addLayout(header)
        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack, 1)
        row.addWidget(content, 1)
        self.setCentralWidget(shell)

        self.pages = {
            "dashboard": DashboardPage(repo, self),
            "experiments": ExperimentsPage(repo, self),
            "calculations": CalculationsPage(repo, self),
            "assessment": AssessmentPage(repo, self),
            "reports": ReportsPage(repo, self),
            "settings": SettingsPage(repo, self),
            "workspace": WorkspacePage(repo, self),
        }
        for code in ("U1", "U2", "U3", "U4", "U5"):
            self.pages[code] = UnitPage(repo, self, code)
        for page in self.pages.values():
            self.stack.addWidget(page)
        self.apply_saved_settings()
        self._restore_geometry()
        self.show_page("dashboard")

    def show_page(self, key: str) -> None:
        self.stack.setCurrentWidget(self.pages[key])
        if key in self.nav_buttons:
            self.nav_buttons[key].setChecked(True)
        if key == "dashboard":
            self.pages["dashboard"].refresh()
        elif key == "experiments":
            self.pages["experiments"].refresh()
        elif key == "reports":
            self.pages["reports"].refresh()
        elif key == "assessment":
            self.pages["assessment"].refresh()
        elif key in {"U1", "U2", "U3", "U4", "U5"}:
            self.pages[key].refresh()

    def show_unit(self, code: str) -> None:
        self.show_page(code)

    def open_mechanism(self, code: str) -> None:
        self.pages["workspace"].open_mechanism(code)
        self.stack.setCurrentWidget(self.pages["workspace"])
        self.status(f"Opened {code}")

    def open_pipeline(self) -> None:
        self.pages["workspace"].open_pipeline()
        self.stack.setCurrentWidget(self.pages["workspace"])
        self.status("Opened the animation pipeline check")

    def toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def status(self, message: str) -> None:
        self.statusBar().showMessage(message, 8000)

    def apply_saved_settings(self) -> None:
        self.theme_name = self.repo.setting("theme", "light") or "light"
        self.faculty = self.repo.setting("user_role", "student") == "faculty"
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(load_stylesheet(self.theme_name))
        self.role_label.setText("Faculty" if self.faculty else "Student")
        self.pages["workspace"].apply_theme(self.theme_name)

    def _restore_geometry(self) -> None:
        width = int(self.repo.setting("window_w", "1440") or 1440)
        height = int(self.repo.setting("window_h", "900") or 900)
        self.resize(max(1180, width), max(760, height))
        raw_x = self.repo.setting("window_x")
        raw_y = self.repo.setting("window_y")
        if raw_x is None or raw_y is None:
            return
        point = QPoint(int(raw_x), int(raw_y))
        for screen in QGuiApplication.screens():
            if screen.availableGeometry().contains(point):
                self.move(point)
                return

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802
        self.repo.set_setting("window_w", str(self.width()))
        self.repo.set_setting("window_h", str(self.height()))
        self.repo.set_setting("window_x", str(self.x()))
        self.repo.set_setting("window_y", str(self.y()))
        super().closeEvent(event)
