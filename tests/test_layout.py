"""The window keeps navigation, playback and drawings in separate regions."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QGraphicsSimpleTextItem, QGraphicsTextItem

from mechanismlab.data.database import Database
from mechanismlab.data.repository import Repository
from mechanismlab.gui.main_window import MainWindow


def _overlap(first, second) -> bool:
    shared = first.geometry().intersected(second.geometry())
    return shared.width() > 2 and shared.height() > 2


def test_workspace_regions_do_not_cover_each_other(tmp_path):
    app = QApplication.instance() or QApplication([])
    database = Database(tmp_path / "lab.db")
    database.initialize()
    window = MainWindow(Repository(database))
    window.resize(1280, 800)
    window.show()
    app.processEvents()
    buttons = list(window.nav_buttons.values())
    for earlier, later in zip(buttons, buttons[1:]):
        assert not _overlap(earlier, later)
    window.open_mechanism("cam-roller")
    app.processEvents()
    bar = window.pages["workspace"].playback_bar
    transport = (bar.play, bar.pause, bar.stop, bar.reset, bar.back, bar.forward)
    for earlier, later in zip(transport, transport[1:]):
        assert not _overlap(earlier, later)
    page = window.pages["workspace"]
    assert page.view.height() >= 160
    assert page.tabs.height() >= 300
    assert page.graphs.canvas.height() >= 180
    assert page.playback_bar.height() >= 60
    texts = [
        item
        for item in page.view.scene.items()
        if isinstance(item, (QGraphicsTextItem, QGraphicsSimpleTextItem))
    ]
    assert len(texts) < 40
    window.close()
    database.close()
