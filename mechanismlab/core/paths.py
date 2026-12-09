"""Filesystem locations. All data stays on this computer."""

import sys
from pathlib import Path


def _bundle_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS"))
    return Path(__file__).resolve().parents[2]


def _application_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


ROOT = _application_root()
PACKAGE = _bundle_root() / "mechanismlab"
DATA_DIR = ROOT / "data"
EXPORT_DIR = ROOT / "exports"
LOG_DIR = ROOT / "logs"
STYLE_DIR = PACKAGE / "resources" / "styles"
DB_PATH = DATA_DIR / "mechanismlab.db"

for _directory in (DATA_DIR, EXPORT_DIR, LOG_DIR):
    _directory.mkdir(parents=True, exist_ok=True)
