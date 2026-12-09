"""Open every page and the verified crank without a visible desktop."""

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_API", "pyside6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtWidgets import QApplication  # noqa: E402

from mechanismlab.data.database import Database  # noqa: E402
from mechanismlab.data.repository import Repository  # noqa: E402
from mechanismlab.gui.main_window import MainWindow  # noqa: E402


def main() -> int:
    app = QApplication([])
    database = Database(Path(tempfile.mkdtemp()) / "smoke.db")
    database.initialize()
    window = MainWindow(Repository(database))
    window.resize(1440, 900)
    window.show()
    app.processEvents()
    for key in (
        "dashboard",
        "U1",
        "U2",
        "U3",
        "U4",
        "U5",
        "experiments",
        "calculations",
        "assessment",
        "reports",
        "settings",
    ):
        window.show_page(key)
        app.processEvents()

    window.open_mechanism("beam-engine")
    app.processEvents()
    beam = window.pages["workspace"].results.solution.toPlainText()
    if "Grashof" not in beam:
        print(beam[:800])
        raise SystemExit("Beam engine did not show the Grashof check")

    window.open_mechanism("cam-roller")
    app.processEvents()
    cam = window.pages["workspace"].results.solution.toPlainText()
    if "48" not in cam:
        raise SystemExit("Roller cam did not show the prime circle 40 + 8")
    window.open_mechanism("spur-gears")
    app.processEvents()
    spur = window.pages["workspace"].results.solution.toPlainText()
    if "120" not in spur:
        raise SystemExit("Spur pair did not show the 120 mm centre distance")
    window.open_mechanism("epicyclic-train")
    app.processEvents()
    epi = window.pages["workspace"].results.solution.toPlainText()
    if "80" not in epi:
        raise SystemExit("Epicyclic train did not show the 80-tooth ring")

    window.open_pipeline()
    page = window.pages["workspace"]
    app.processEvents()
    speed = page.results.labels["speed"].text()
    position = page.results.labels["x"].text()
    if "160" not in speed or "80" not in position:
        raise SystemExit(f"Pipeline crank at t = 0 was {position}, {speed}")
    page.playback.play()
    for _ in range(8):
        page._tick()
        app.processEvents()
    if not page.playback.playing and page.playback.time_s == 0:
        raise SystemExit("Playback did not advance")

    export = ROOT / "exports"
    export.mkdir(exist_ok=True)
    window.grab().save(str(export / "phase1_workspace.png"), "PNG")
    window.show_page("dashboard")
    app.processEvents()
    window.grab().save(str(export / "phase1_dashboard.png"), "PNG")
    print("SMOKE_OK")
    print(f"beam_has_grashof time_s={page.playback.time_s:.3f} speed={speed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
