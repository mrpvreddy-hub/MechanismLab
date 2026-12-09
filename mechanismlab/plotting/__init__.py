"""CSV and PNG export. Neither function opens a window."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.figure import Figure


def write_csv(path: Path, columns: dict[str, np.ndarray], note: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(columns)
    if not keys:
        raise ValueError("There is no numerical series to export.")
    length = len(columns[keys[0]])
    with path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(f"# {note}\n")
        handle.write(",".join(keys) + "\n")
        for index in range(length):
            handle.write(",".join(f"{float(columns[key][index]):.8g}" for key in keys) + "\n")


def write_figure_png(path: Path, figure: Figure) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150, bbox_inches="tight", facecolor=figure.get_facecolor())
