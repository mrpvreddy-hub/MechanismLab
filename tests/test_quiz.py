"""The seeded quiz uses the same relations as the kinematic tests."""

from pathlib import Path

import pytest

from mechanismlab.assessment import grade
from mechanismlab.data.database import Database
from mechanismlab.data.questions import QUESTIONS
from mechanismlab.data.repository import Repository
from mechanismlab.kinematics.geartrain import centre_distance, compound_ratio, minimum_pinion_teeth


def test_every_outcome_has_three_questions(tmp_path: Path):
    database = Database(tmp_path / "lab.db")
    database.initialize()
    repo = Repository(database)
    assert len(QUESTIONS) == 15
    total = 0
    for row in repo.assessments():
        count = repo.question_count(row["id"])
        assert count == 3
        total += count
    assert total == 15
    database.close()


def test_gear_questions_match_the_solver():
    centre = next(item for item in QUESTIONS if "centre distance" in item[1])
    assert centre[3] == "120 mm"
    assert centre_distance(4, 20, 40) == 120
    train = next(item for item in QUESTIONS if "compound train" in item[1])
    assert train[3] == "0.16"
    assert compound_ratio(20, 50, 20, 50) == pytest.approx(0.16)
    teeth = next(item for item in QUESTIONS if "rack" in item[1])
    assert teeth[3] == "18 teeth"
    assert minimum_pinion_teeth(20) == 18


def test_unanswered_question_scores_nothing():
    score, maximum, detail = grade([("q", "1", 1.0)], {})
    assert score == 0
    assert maximum == 1
    assert detail[0]["correct"] is False
    score, _, detail = grade([("q", "1", 1.0)], {"q": "1"})
    assert score == 1
    assert detail[0]["correct"] is True
