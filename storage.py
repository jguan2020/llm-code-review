from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from typing import Optional


@dataclass
class SubmissionRecord:
    """Domain model stored in SQLite."""

    language: str
    code: str


class SubmissionStore:
    """Handles all persistence for the single active submission."""

    def __init__(self, database_path: Optional[Path] = None) -> None:
        if database_path is None:
            self._database_path = Path(__file__).with_name("submissions.db")
        else:
            self._database_path = Path(database_path)
        self._lock = Lock()
        self._connection = sqlite3.connect(
            self._database_path, check_same_thread=False
        )
        self._connection.row_factory = sqlite3.Row
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        with self._lock:
            self._connection.execute(
                """
                CREATE TABLE IF NOT EXISTS submissions (
                    id INTEGER PRIMARY KEY CHECK(id = 1),
                    language TEXT NOT NULL,
                    code TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            self._connection.commit()

    def save(self, submission: SubmissionRecord) -> None:
        with self._lock:
            self._connection.execute(
                """
                INSERT INTO submissions (id, language, code)
                VALUES (1, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    language=excluded.language,
                    code=excluded.code,
                    created_at=CURRENT_TIMESTAMP
                """,
                (submission.language, submission.code),
            )
            self._connection.commit()

    def get_latest(self) -> Optional[SubmissionRecord]:
        with self._lock:
            cursor = self._connection.execute(
                "SELECT language, code FROM submissions WHERE id = 1 LIMIT 1"
            )
            row = cursor.fetchone()

        if row is None:
            return None

        return SubmissionRecord(language=row["language"], code=row["code"])

    def close(self) -> None:
        with self._lock:
            self._connection.close()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass
