"""SQLite-backed evidence storage for observations and diagnostics."""

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from src.models.diagnostic import Diagnostic
from src.models.observation import Observation


class EvidenceStore:
    """Persist immutable monitoring evidence in a local SQLite database."""

    def __init__(self, database_path: str | Path | None = None) -> None:
        if database_path is None:
            data_directory = Path(
                os.environ.get(
                    "OPTIMUS_DATA_DIR",
                    str(Path.home() / ".optimus-prime"),
                )
            ).expanduser()
            data_directory.mkdir(parents=True, exist_ok=True)
            database_path = data_directory / "evidence.sqlite3"
        elif str(database_path) != ":memory:":
            path = Path(database_path).expanduser()
            path.parent.mkdir(parents=True, exist_ok=True)
            database_path = path

        self._connection = sqlite3.connect(str(database_path))
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._initialize()

    def _initialize(self) -> None:
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS observations (
                id TEXT PRIMARY KEY,
                target TEXT NOT NULL,
                check_type TEXT NOT NULL,
                outcome TEXT NOT NULL,
                observed_at TEXT NOT NULL,
                duration_ms REAL,
                status_code INTEGER,
                final_url TEXT,
                redirect_location TEXT,
                error_kind TEXT
            )
            """
        )
        self._connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_observations_target_time
            ON observations (target, observed_at DESC)
            """
        )
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS diagnostics (
                id TEXT PRIMARY KEY,
                observation_id TEXT NOT NULL,
                rule_id TEXT NOT NULL,
                category TEXT NOT NULL,
                severity TEXT NOT NULL,
                summary TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (observation_id)
                    REFERENCES observations (id)
                    ON DELETE CASCADE
            )
            """
        )
        self._connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_diagnostics_observation_time
            ON diagnostics (observation_id, created_at DESC)
            """
        )
        self._connection.commit()

    def save_observation(self, observation: Observation) -> bool:
        """Save an observation once; return False for a duplicate ID."""

        with self._connection:
            cursor = self._connection.execute(
                """
                INSERT INTO observations (
                    id, target, check_type, outcome, observed_at,
                    duration_ms, status_code, final_url,
                    redirect_location, error_kind
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO NOTHING
                """,
                (
                    observation.id,
                    observation.target,
                    observation.check_type,
                    observation.outcome,
                    observation.observed_at.astimezone(timezone.utc).isoformat(),
                    observation.duration_ms,
                    observation.status_code,
                    observation.final_url,
                    observation.redirect_location,
                    observation.error_kind,
                ),
            )
        return cursor.rowcount == 1

    def save_diagnostic(self, diagnostic: Diagnostic) -> bool:
        """Save a diagnostic linked to an existing observation."""

        with self._connection:
            cursor = self._connection.execute(
                """
                INSERT INTO diagnostics (
                    id, observation_id, rule_id, category,
                    severity, summary, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO NOTHING
                """,
                (
                    diagnostic.id,
                    diagnostic.observation_id,
                    diagnostic.rule_id,
                    diagnostic.category,
                    diagnostic.severity,
                    diagnostic.summary,
                    diagnostic.created_at.astimezone(timezone.utc).isoformat(),
                ),
            )
        return cursor.rowcount == 1

    def get_observation(self, observation_id: str) -> Observation | None:
        """Retrieve one observation by its unique identifier."""

        row = self._connection.execute(
            "SELECT * FROM observations WHERE id = ?",
            (observation_id,),
        ).fetchone()
        return self._to_observation(row) if row is not None else None

    def list_observations(
        self,
        target: str | None = None,
        limit: int = 50,
    ) -> list[Observation]:
        """Return newest observations, optionally filtered to one target."""

        if limit < 1:
            raise ValueError("limit must be at least 1")

        if target is None:
            rows = self._connection.execute(
                """
                SELECT * FROM observations
                ORDER BY observed_at DESC, id ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        else:
            rows = self._connection.execute(
                """
                SELECT * FROM observations
                WHERE target = ?
                ORDER BY observed_at DESC, id ASC
                LIMIT ?
                """,
                (target, limit),
            ).fetchall()

        return [self._to_observation(row) for row in rows]

    def list_diagnostics(
        self,
        observation_id: str,
    ) -> list[Diagnostic]:
        """Return diagnostics linked to one observation."""

        rows = self._connection.execute(
            """
            SELECT * FROM diagnostics
            WHERE observation_id = ?
            ORDER BY created_at DESC, id ASC
            """,
            (observation_id,),
        ).fetchall()
        return [self._to_diagnostic(row) for row in rows]

    @staticmethod
    def _to_observation(row: sqlite3.Row) -> Observation:
        return Observation(
            id=row["id"],
            target=row["target"],
            check_type=row["check_type"],
            outcome=row["outcome"],
            observed_at=datetime.fromisoformat(row["observed_at"]),
            duration_ms=row["duration_ms"],
            status_code=row["status_code"],
            final_url=row["final_url"],
            redirect_location=row["redirect_location"],
            error_kind=row["error_kind"],
        )

    @staticmethod
    def _to_diagnostic(row: sqlite3.Row) -> Diagnostic:
        return Diagnostic(
            id=row["id"],
            observation_id=row["observation_id"],
            rule_id=row["rule_id"],
            category=row["category"],
            severity=row["severity"],
            summary=row["summary"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def close(self) -> None:
        """Close the database connection."""

        self._connection.close()

    def __enter__(self) -> "EvidenceStore":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()
