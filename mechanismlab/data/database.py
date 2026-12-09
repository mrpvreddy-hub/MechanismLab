"""SQLite storage. The database file stays in the project data folder."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from mechanismlab.core.constants import CONTENT_REVISION
from mechanismlab.core.paths import DB_PATH

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS units (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    number INTEGER NOT NULL,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    outcomes TEXT NOT NULL,
    sort_order INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS mechanisms (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    unit_id INTEGER NOT NULL REFERENCES units(id),
    module_name TEXT NOT NULL,
    name TEXT NOT NULL,
    syllabus_name TEXT NOT NULL,
    category TEXT NOT NULL,
    summary TEXT NOT NULL,
    status TEXT NOT NULL,
    phase INTEGER NOT NULL,
    dof INTEGER,
    outcomes TEXT NOT NULL,
    learning_json TEXT NOT NULL,
    sort_order INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS mechanism_parameters (
    id INTEGER PRIMARY KEY,
    mechanism_id INTEGER NOT NULL REFERENCES mechanisms(id) ON DELETE CASCADE,
    key TEXT NOT NULL,
    label TEXT NOT NULL,
    unit TEXT NOT NULL,
    value REAL NOT NULL,
    default_value REAL NOT NULL,
    min_value REAL NOT NULL,
    max_value REAL NOT NULL,
    step REAL NOT NULL,
    description TEXT NOT NULL,
    is_integer INTEGER NOT NULL DEFAULT 0,
    sort_order INTEGER NOT NULL,
    UNIQUE (mechanism_id, key)
);

CREATE TABLE IF NOT EXISTS experiments (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    mechanism_id INTEGER REFERENCES mechanisms(id),
    unit_id INTEGER NOT NULL REFERENCES units(id),
    title TEXT NOT NULL,
    objective TEXT NOT NULL,
    theory TEXT NOT NULL,
    procedure TEXT NOT NULL,
    status TEXT NOT NULL,
    sort_order INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS experiment_observations (
    id INTEGER PRIMARY KEY,
    experiment_id INTEGER NOT NULL REFERENCES experiments(id),
    student_id INTEGER REFERENCES students(id),
    observed_at TEXT NOT NULL,
    parameters_json TEXT NOT NULL,
    readings_json TEXT NOT NULL,
    result_text TEXT NOT NULL,
    conclusion TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS simulation_history (
    id INTEGER PRIMARY KEY,
    mechanism_id INTEGER REFERENCES mechanisms(id),
    mechanism_code TEXT NOT NULL,
    title TEXT NOT NULL,
    accessed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    roll_number TEXT UNIQUE,
    role TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS assessments (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    course_outcome TEXT NOT NULL,
    description TEXT NOT NULL,
    unit_scope TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY,
    assessment_id INTEGER NOT NULL REFERENCES assessments(id) ON DELETE CASCADE,
    prompt TEXT NOT NULL,
    question_type TEXT NOT NULL,
    options_json TEXT NOT NULL,
    answer TEXT NOT NULL,
    explanation TEXT NOT NULL,
    marks REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS assessment_results (
    id INTEGER PRIMARY KEY,
    assessment_id INTEGER NOT NULL REFERENCES assessments(id),
    student_id INTEGER NOT NULL REFERENCES students(id),
    score REAL NOT NULL,
    max_score REAL NOT NULL,
    taken_at TEXT NOT NULL,
    detail_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS application_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""

DROP_ORDER = [
    "assessment_results",
    "questions",
    "assessments",
    "experiment_observations",
    "experiments",
    "simulation_history",
    "mechanism_parameters",
    "mechanisms",
    "students",
    "units",
    "application_settings",
]


class Database:
    def __init__(self, path: Path | None = None) -> None:
        self.path = Path(path) if path else DB_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def close(self) -> None:
        self.conn.close()

    def initialize(self) -> None:
        from mechanismlab.data.seed import seed

        current = self._revision()
        if current != CONTENT_REVISION:
            self._drop_all()
        self.conn.executescript(SCHEMA)
        self.conn.commit()
        if current != CONTENT_REVISION or self._empty():
            seed(self.conn)
            self.set_setting("content_revision", CONTENT_REVISION)

    def set_setting(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO application_settings(key, value) VALUES(?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        self.conn.commit()

    def _revision(self) -> str | None:
        try:
            row = self.conn.execute(
                "SELECT value FROM application_settings WHERE key = 'content_revision'"
            ).fetchone()
        except sqlite3.OperationalError:
            return None
        return None if row is None else row["value"]

    def _empty(self) -> bool:
        try:
            row = self.conn.execute("SELECT COUNT(*) AS n FROM units").fetchone()
        except sqlite3.OperationalError:
            return True
        return row["n"] == 0

    def _drop_all(self) -> None:
        self.conn.execute("PRAGMA foreign_keys = OFF")
        for name in DROP_ORDER:
            self.conn.execute(f"DROP TABLE IF EXISTS {name}")
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.commit()
