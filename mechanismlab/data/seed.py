"""Load the syllabus catalog into a new database."""

from __future__ import annotations

import json
import sqlite3

from mechanismlab.data.catalog import COURSE_OUTCOMES, MECHANISMS, UNITS
from mechanismlab.data.questions import QUESTIONS


def seed(conn: sqlite3.Connection) -> None:
    unit_ids = {}
    for index, unit in enumerate(UNITS):
        cursor = conn.execute(
            "INSERT INTO units(code, number, title, summary, outcomes, sort_order) VALUES(?, ?, ?, ?, ?, ?)",
            (unit["code"], unit["number"], unit["title"], unit["summary"], unit["outcomes"], index),
        )
        unit_ids[unit["code"]] = cursor.lastrowid

    for index, item in enumerate(MECHANISMS):
        cursor = conn.execute(
            """
            INSERT INTO mechanisms(
                code, unit_id, module_name, name, syllabus_name, category, summary,
                status, phase, dof, outcomes, learning_json, sort_order
            ) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["code"],
                unit_ids[item["unit"]],
                item["module"],
                item["name"],
                item["syllabus_name"],
                item["category"],
                item["summary"],
                item["status"],
                item["phase"],
                item["dof"],
                item["outcomes"],
                json.dumps(item["learning"], ensure_ascii=False),
                index,
            ),
        )
        mechanism_id = cursor.lastrowid
        for order, param in enumerate(item["params"]):
            conn.execute(
                """
                INSERT INTO mechanism_parameters(
                    mechanism_id, key, label, unit, value, default_value, min_value,
                    max_value, step, description, is_integer, sort_order
                ) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    mechanism_id,
                    param["key"],
                    param["label"],
                    param["unit"],
                    param["value"],
                    param["value"],
                    param["minimum"],
                    param["maximum"],
                    param["step"],
                    param["description"],
                    1 if param["integer"] else 0,
                    order,
                ),
            )
        conn.execute(
            """
            INSERT INTO experiments(
                code, mechanism_id, unit_id, title, objective, theory, procedure, status, sort_order
            ) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                f"exp-{item['code']}",
                mechanism_id,
                unit_ids[item["unit"]],
                f"Study of {item['name']}",
                item["learning"]["objective"],
                item["learning"]["introduction"],
                "1. Open the workspace, read the construction, and press Play.\n"
                "2. Record the parameters and the displacement, velocity and acceleration from the results panel.\n"
                "3. Open the graphs and check one instant against the same results.\n"
                "4. Change one parameter inside its limits and note what changed.\n"
                "5. Save the observation and a conclusion. Export the PDF from Experiment reports.",
                "planned",
                index,
            ),
        )

    for outcome in COURSE_OUTCOMES:
        conn.execute(
            """
            INSERT INTO assessments(code, title, course_outcome, description, unit_scope)
            VALUES(?, ?, ?, ?, ?)
            """,
            (
                outcome["code"],
                outcome["code"],
                outcome["code"],
                outcome["statement"],
                outcome["unit_scope"],
            ),
        )
    assessment_ids = {
        row["code"]: row["id"]
        for row in conn.execute("SELECT id, code FROM assessments")
    }
    for code, prompt, options, answer, explanation, marks in QUESTIONS:
        conn.execute(
            """
            INSERT INTO questions(
                assessment_id, prompt, question_type, options_json, answer, explanation, marks
            ) VALUES(?, ?, ?, ?, ?, ?, ?)
            """,
            (
                assessment_ids[code],
                prompt,
                "single",
                json.dumps(options, ensure_ascii=False),
                answer,
                explanation,
                marks,
            ),
        )

    conn.execute(
        "INSERT INTO students(name, roll_number, role) VALUES(?, ?, ?)",
        ("Student", "ME-STUDENT", "student"),
    )
    defaults = {
        "theme": "light",
        "user_role": "student",
        "student_name": "Student",
        "animation_speed": "1",
        "content_revision": "phase1-r1",
    }
    for key, value in defaults.items():
        conn.execute(
            "INSERT INTO application_settings(key, value) VALUES(?, ?)",
            (key, value),
        )
    conn.commit()
