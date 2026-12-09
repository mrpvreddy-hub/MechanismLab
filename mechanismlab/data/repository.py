"""Read and update the local laboratory database."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime

from mechanismlab.core.exceptions import ValidationError
from mechanismlab.data.database import Database


@dataclass
class UnitRecord:
    id: int
    code: str
    number: int
    title: str
    summary: str
    outcomes: str


@dataclass
class MechanismRecord:
    id: int
    code: str
    unit_code: str
    unit_title: str
    module_name: str
    name: str
    syllabus_name: str
    category: str
    summary: str
    status: str
    phase: int
    dof: int | None
    outcomes: str
    learning: dict


@dataclass
class ParameterRecord:
    id: int
    mechanism_id: int
    key: str
    label: str
    unit: str
    value: float
    default_value: float
    minimum: float
    maximum: float
    step: float
    description: str
    integer: bool


@dataclass
class ExperimentRecord:
    id: int
    code: str
    mechanism_code: str
    mechanism_name: str
    unit_code: str
    title: str
    objective: str
    theory: str
    procedure: str
    status: str


@dataclass
class ObservationRecord:
    id: int
    experiment_id: int
    title: str
    observed_at: str
    parameters_json: str
    readings: str
    conclusion: str
    student_name: str


@dataclass
class HistoryRecord:
    mechanism_code: str
    title: str
    accessed_at: str


class Repository:
    def __init__(self, database: Database) -> None:
        self.db = database
        self.conn = database.conn

    def setting(self, key: str, default: str | None = None) -> str | None:
        row = self.conn.execute(
            "SELECT value FROM application_settings WHERE key = ?", (key,)
        ).fetchone()
        return default if row is None else row["value"]

    def set_setting(self, key: str, value: str) -> None:
        self.db.set_setting(key, value)
        if key == "student_name":
            self.conn.execute("UPDATE students SET name = ? WHERE id = 1", (value,))
            self.conn.commit()

    def units(self) -> list[UnitRecord]:
        rows = self.conn.execute("SELECT * FROM units ORDER BY sort_order").fetchall()
        return [UnitRecord(r["id"], r["code"], r["number"], r["title"], r["summary"], r["outcomes"]) for r in rows]

    def mechanisms(self, unit_code: str | None = None) -> list[MechanismRecord]:
        sql = """
            SELECT m.*, u.code AS unit_code, u.title AS unit_title
            FROM mechanisms m JOIN units u ON u.id = m.unit_id
        """
        if unit_code:
            rows = self.conn.execute(sql + " WHERE u.code = ? ORDER BY m.sort_order", (unit_code,)).fetchall()
        else:
            rows = self.conn.execute(sql + " ORDER BY m.sort_order").fetchall()
        return [self._mechanism(row) for row in rows]

    def mechanism(self, code: str) -> MechanismRecord:
        row = self.conn.execute(
            """
            SELECT m.*, u.code AS unit_code, u.title AS unit_title
            FROM mechanisms m JOIN units u ON u.id = m.unit_id
            WHERE m.code = ?
            """,
            (code,),
        ).fetchone()
        if row is None:
            raise ValidationError(f"No syllabus topic has the code {code}.")
        return self._mechanism(row)

    def mechanisms_for_outcome(self, outcome: str) -> list[MechanismRecord]:
        return [item for item in self.mechanisms() if outcome in item.outcomes.split(", ")]

    def parameters(self, mechanism_id: int) -> list[ParameterRecord]:
        rows = self.conn.execute(
            "SELECT * FROM mechanism_parameters WHERE mechanism_id = ? ORDER BY sort_order",
            (mechanism_id,),
        ).fetchall()
        return [
            ParameterRecord(
                r["id"], r["mechanism_id"], r["key"], r["label"], r["unit"], r["value"],
                r["default_value"], r["min_value"], r["max_value"], r["step"],
                r["description"], bool(r["is_integer"]),
            )
            for r in rows
        ]

    def update_parameter(self, mechanism_id: int, key: str, value: float) -> None:
        row = self.conn.execute(
            "SELECT * FROM mechanism_parameters WHERE mechanism_id = ? AND key = ?",
            (mechanism_id, key),
        ).fetchone()
        if row is None:
            raise ValidationError(f"Unknown parameter {key}.")
        if value < row["min_value"] - 1e-9 or value > row["max_value"] + 1e-9:
            raise ValidationError(
                f"{row['label']} must lie between {row['min_value']} and {row['max_value']} {row['unit']}."
            )
        if row["is_integer"] and abs(value - round(value)) > 1e-6:
            raise ValidationError(f"{row['label']} must be a whole number.")
        self.conn.execute(
            "UPDATE mechanism_parameters SET value = ? WHERE id = ?",
            (float(value), row["id"]),
        )
        self.conn.commit()

    def reset_parameters(self, mechanism_id: int) -> None:
        self.conn.execute(
            "UPDATE mechanism_parameters SET value = default_value WHERE mechanism_id = ?",
            (mechanism_id,),
        )
        self.conn.commit()

    def remember_visit(self, code: str, title: str, mechanism_id: int | None) -> None:
        self.conn.execute(
            "INSERT INTO simulation_history(mechanism_id, mechanism_code, title, accessed_at) VALUES(?, ?, ?, ?)",
            (mechanism_id, code, title, datetime.now().isoformat(timespec="seconds")),
        )
        self.conn.commit()

    def recent(self, limit: int = 8) -> list[HistoryRecord]:
        rows = self.conn.execute(
            "SELECT mechanism_code, title, accessed_at FROM simulation_history ORDER BY id DESC"
        ).fetchall()
        seen = []
        found = set()
        for row in rows:
            if row["mechanism_code"] in found:
                continue
            found.add(row["mechanism_code"])
            seen.append(HistoryRecord(row["mechanism_code"], row["title"], row["accessed_at"]))
            if len(seen) >= limit:
                break
        return seen

    def explored_codes(self) -> set[str]:
        rows = self.conn.execute(
            "SELECT DISTINCT mechanism_code FROM simulation_history WHERE mechanism_id IS NOT NULL"
        ).fetchall()
        return {row["mechanism_code"] for row in rows}

    def experiments(self, unit_code: str | None = None) -> list[ExperimentRecord]:
        sql = """
            SELECT e.*, m.code AS mechanism_code, m.name AS mechanism_name, u.code AS unit_code
            FROM experiments e
            JOIN mechanisms m ON m.id = e.mechanism_id
            JOIN units u ON u.id = e.unit_id
        """
        if unit_code:
            rows = self.conn.execute(sql + " WHERE u.code = ? ORDER BY e.sort_order", (unit_code,)).fetchall()
        else:
            rows = self.conn.execute(sql + " ORDER BY e.sort_order").fetchall()
        return [
            ExperimentRecord(
                r["id"], r["code"], r["mechanism_code"], r["mechanism_name"], r["unit_code"],
                r["title"], r["objective"], r["theory"], r["procedure"], r["status"],
            )
            for r in rows
        ]

    def save_observation(self, experiment_id: int, parameters: dict, readings: str, conclusion: str) -> int:
        if not readings.strip():
            raise ValidationError("Write an observation before saving.")
        student = self.conn.execute("SELECT id, name FROM students WHERE id = 1").fetchone()
        cursor = self.conn.execute(
            """
            INSERT INTO experiment_observations(
                experiment_id, student_id, observed_at, parameters_json, readings_json, result_text, conclusion
            ) VALUES(?, ?, ?, ?, ?, ?, ?)
            """,
            (
                experiment_id,
                student["id"],
                datetime.now().isoformat(timespec="seconds"),
                json.dumps(parameters, ensure_ascii=False),
                readings.strip(),
                "",
                conclusion.strip(),
            ),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def observations(self) -> list[ObservationRecord]:
        rows = self.conn.execute(
            """
            SELECT o.*, e.title AS title, s.name AS student_name
            FROM experiment_observations o
            JOIN experiments e ON e.id = o.experiment_id
            LEFT JOIN students s ON s.id = o.student_id
            ORDER BY o.id DESC
            """
        ).fetchall()
        return [
            ObservationRecord(
                r["id"], r["experiment_id"], r["title"], r["observed_at"],
                r["parameters_json"], r["readings_json"], r["conclusion"], r["student_name"] or "",
            )
            for r in rows
        ]

    def delete_observation(self, observation_id: int) -> None:
        self.conn.execute("DELETE FROM experiment_observations WHERE id = ?", (observation_id,))
        self.conn.commit()

    def assessments(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM assessments ORDER BY code").fetchall())

    def question_count(self, assessment_id: int) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) AS n FROM questions WHERE assessment_id = ?", (assessment_id,)
        ).fetchone()
        return int(row["n"])

    def questions(self, assessment_id: int) -> list[sqlite3.Row]:
        return list(
            self.conn.execute(
                "SELECT * FROM questions WHERE assessment_id = ? ORDER BY id",
                (assessment_id,),
            ).fetchall()
        )

    def save_result(self, assessment_id: int, score: float, maximum: float, detail: list) -> None:
        student = self.conn.execute("SELECT id FROM students WHERE id = 1").fetchone()
        self.conn.execute(
            """
            INSERT INTO assessment_results(assessment_id, student_id, score, max_score, taken_at, detail_json)
            VALUES(?, ?, ?, ?, ?, ?)
            """,
            (
                assessment_id,
                student["id"],
                score,
                maximum,
                datetime.now().isoformat(timespec="seconds"),
                json.dumps(detail, ensure_ascii=False),
            ),
        )
        self.conn.commit()

    def counts(self) -> dict[str, int]:
        topics = self.conn.execute("SELECT COUNT(*) AS n FROM mechanisms").fetchone()["n"]
        ready = self.conn.execute(
            "SELECT COUNT(*) AS n FROM mechanisms WHERE status IN ('implemented', 'validated')"
        ).fetchone()["n"]
        return {"topics": int(topics), "ready": int(ready), "explored": len(self.explored_codes())}

    def _mechanism(self, row: sqlite3.Row) -> MechanismRecord:
        return MechanismRecord(
            row["id"], row["code"], row["unit_code"], row["unit_title"], row["module_name"],
            row["name"], row["syllabus_name"], row["category"], row["summary"], row["status"],
            row["phase"], row["dof"], row["outcomes"], json.loads(row["learning_json"]),
        )
