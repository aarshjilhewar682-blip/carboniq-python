"""SQLite assessment history storage (integrated from Phoenix-00777/carbon-iq backend)."""

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict

import pandas as pd

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "carboniq.db"


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                profile TEXT NOT NULL,
                total_t REAL NOT NULL,
                rating TEXT NOT NULL
            )
            """
        )


def save_assessment(profile: Dict[str, Any], result: Dict[str, Any]) -> None:
    init_db()
    total_t = round(float(result["total_annual_tons"]), 2)
    rating = str(result["rating"]["grade"])
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO assessments(profile, total_t, rating) VALUES (?, ?, ?)",
            (json.dumps(profile), total_t, rating),
        )


def load_history() -> pd.DataFrame:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT id, created_at, total_t, rating FROM assessments ORDER BY id DESC",
            conn,
        )


def clear_history() -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM assessments")
