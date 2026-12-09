"""Database seed and a round trip of an observation."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib.figure import Figure

from mechanismlab.data.database import Database
from mechanismlab.data.repository import Repository
from mechanismlab.plotting import write_csv, write_figure_png
from mechanismlab.reports import write_observation_pdf


def test_seed_covers_the_syllabus(tmp_path: Path):
    database = Database(tmp_path / "lab.db")
    database.initialize()
    repo = Repository(database)
    counts = repo.counts()
    assert counts["topics"] >= 80
    from mechanismlab.models.registry import VALIDATED

    assert counts["ready"] == len(VALIDATED)
    assert len(repo.units()) == 5
    assert len(repo.assessments()) == 5
    assert len(repo.experiments()) == counts["topics"]
    beam = repo.mechanism("beam-engine")
    assert beam.status == "validated"
    assert beam.dof == 1
    repo.update_parameter(beam.id, "crank_mm", 70)
    crank = next(item for item in repo.parameters(beam.id) if item.key == "crank_mm")
    assert crank.value == 70
    repo.reset_parameters(beam.id)
    database.close()


def test_observation_round_trip(tmp_path: Path):
    database = Database(tmp_path / "lab.db")
    database.initialize()
    repo = Repository(database)
    experiment = repo.experiments()[0]
    repo.save_observation(experiment.id, {"crank_mm": 60}, "The check passed.", "Ready for the next phase.")
    saved = repo.observations()
    assert saved[0].readings == "The check passed."
    database.close()


def test_exports(tmp_path: Path):
    import numpy as np

    columns = {"time_s": np.array([0.0, 0.5]), "omega_rad_s": np.array([2.0, 2.0])}
    csv_path = tmp_path / "series.csv"
    write_csv(csv_path, columns, "test series")
    text = csv_path.read_text(encoding="utf-8")
    assert text.startswith("# test series")
    assert "time_s,omega_rad_s" in text
    figure = Figure()
    axis = figure.add_subplot(111)
    axis.plot([0, 1], [0, 1])
    png_path = tmp_path / "graph.png"
    write_figure_png(png_path, figure)
    assert png_path.stat().st_size > 1000
    pdf_path = tmp_path / "note.pdf"
    write_observation_pdf(
        pdf_path,
        {
            "student": "Student",
            "title": "Study of the beam engine",
            "observed_at": "2026-12-08",
            "status": "planned",
            "objective": "Read the fixed link.",
            "parameters": "crank_mm = 60",
            "readings": "Noted.",
            "conclusion": "Phase 1 record.",
        },
    )
    assert pdf_path.stat().st_size > 500
