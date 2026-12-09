"""Score a quiz from the stored answer text. Unanswered questions score nothing."""

from __future__ import annotations


def grade(items: list[tuple[str, str, float]], chosen: dict[str, str]) -> tuple[float, float, list[dict]]:
    """``items`` is (key, correct answer, marks). ``chosen`` maps the key to the selected option."""
    score = 0.0
    maximum = 0.0
    detail = []
    for key, answer, marks in items:
        maximum += marks
        selected = chosen.get(key, "")
        correct = selected == answer and selected != ""
        if correct:
            score += marks
        detail.append({"key": key, "selected": selected, "answer": answer, "correct": correct, "marks": marks})
    return score, maximum, detail
