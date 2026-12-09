"""Application entry."""

from __future__ import annotations

import logging
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QMessageBox

from mechanismlab.core.constants import APP_TITLE, COLLEGE
from mechanismlab.core.paths import LOG_DIR
from mechanismlab.data.database import Database
from mechanismlab.data.repository import Repository
from mechanismlab.gui.icon import app_icon
from mechanismlab.gui.main_window import MainWindow


def setup_logging() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(LOG_DIR / "mechanismlab.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def main(argv: list[str] | None = None) -> int:
    setup_logging()
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(argv if argv is not None else sys.argv)
    app.setApplicationName("MechanismLab")
    app.setOrganizationName(COLLEGE)
    app.setStyle("Fusion")
    app.setWindowIcon(app_icon())

    def report(exc_type, value, traceback_obj) -> None:
        logging.exception("Unhandled error", exc_info=(exc_type, value, traceback_obj))
        QMessageBox.critical(None, APP_TITLE, f"{exc_type.__name__}: {value}")

    sys.excepthook = report
    database = Database()
    database.initialize()
    window = MainWindow(Repository(database))
    window.show()
    return app.exec()
