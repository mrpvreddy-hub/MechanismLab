"""Unit I lecture examples stay tied to the tested mobility equation."""

from mechanismlab.data.catalog import MECHANISMS
from mechanismlab.education.lecture_examples import DOF_EXAMPLES, LECTURE_NOTES
from mechanismlab.kinematics.dof import planar_mobility


def test_lecture_counts_match_planar_mobility():
    assert len(DOF_EXAMPLES) == 7
    for example in DOF_EXAMPLES:
        solved = planar_mobility(example.n, example.j1, example.j2)
        assert solved.ok
        assert f"F = {example.mobility}" in solved.final_answer
        assert example.mobility == 3 * (example.n - 1) - 2 * example.j1 - example.j2


def test_lecture_notes_appear_on_the_matching_topics():
    by_code = {item["code"]: item for item in MECHANISMS}
    for code, note in LECTURE_NOTES.items():
        assert code in by_code
        assert by_code[code]["learning"]["numerical_example"] == note


def test_calculations_page_works_a_lecture_figure():
    import os

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    from mechanismlab.gui.pages.calculations_page import CalculationsPage

    app = QApplication.instance() or QApplication([])
    page = CalculationsPage(None, None)
    page._show_lecture(0)
    app.processEvents()
    text = page.output.toPlainText()
    assert "roof truss" in text
    assert "F = 0" in text
    assert "multiplied by 2" in text
    page._show_lecture(5)
    assert "F = 2" in page.output.toPlainText()


def test_known_lecture_answers():
    answers = {example.title: example.mobility for example in DOF_EXAMPLES}
    assert answers["Triangle on a fixed base"] == 0
    assert answers["Four-bar chain"] == 1
    assert answers["Slider-crank chain"] == 1
    assert answers["Six-bar linkage on one frame"] == 1
    assert answers["Three bars meeting at one pin"] == -1
    assert answers["Cam with a roller that can spin"] == 2
    assert answers["Cam with the roller fixed to the follower"] == 1
