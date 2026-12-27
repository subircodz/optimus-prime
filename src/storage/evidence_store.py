"""SQLite-backed evidence storage with resumable, idempotent batch claims."""

import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

from src.models.diagnostic import Diagnostic
from src.models.observation import Observation


class EvidenceStore:
    """Persist immutable evidence and coordinate duplicate batch submissions."""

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

        self._connection = sqlite3.connect(
            str(database_path),
            timeout=30,
        )
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.execute("PRAGMA busy_timeout = 30000")
        self._connection.execute("PRAGMA journal_mode = WAL")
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
        self._ensure_column("observations", "attempts", "INTEGER NOT NULL DEFAULT 1")
        self._ensure_column("observations", "retry_errors", "TEXT NOT NULL DEFAULT '[]'")
        self._ensure_column("observations", "idempotency_key", "TEXT")
        self._connection.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_observations_idempotency
            ON observations (idempotency_key)
            WHERE idempotency_key IS NOT NULL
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
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS check_claims (
                idempotency_key TEXT PRIMARY KEY,
                status TEXT NOT NULL CHECK(status IN ('running', 'completed')),
                lease_until TEXT,
                observation_id TEXT,
                claim_token TEXT,
                updated_at TEXT NOT NULL
            )
            """
        )
        self._ensure_column("check_claims", "claim_token", "TEXT")
        self._connection.commit()

    def _ensure_column(self, table: str, column: str, declaration: str) -> None:
        columns = {
            row["name"]
            for row in self._connection.execute(f"PRAGMA table_info({table})")
        }
        if column not in columns:
            self._connection.execute(
                f"ALTER TABLE {table} ADD COLUMN {column} {declaration}"
            )

    def claim_check(
        self,
        idempotency_key: str,
        claim_token: str,
        lease_seconds: int = 180,
    ) -> bool:
        """Atomically claim a target check under a unique owner token."""

        if not claim_token:
            raise ValueError("claim_token cannot be empty")
        if lease_seconds < 1:
            raise ValueError("lease_seconds must be at least 1")

        now = datetime.now(timezone.utc)
        now_text = now.isoformat()
        lease_text = (now + timedelta(seconds=lease_seconds)).isoformat()
        connection = self._connection
        connection.execute("BEGIN IMMEDIATE")
        try:
            row = connection.execute(
                "SELECT status, lease_until FROM check_claims WHERE idempotency_key = ?",
                (idempotency_key,),
            ).fetchone()

            if row is None:
                connection.execute(
                    """
                    INSERT INTO check_claims (
                        idempotency_key, status, lease_until, claim_token, updated_at
                    ) VALUES (?, 'running', ?, ?, ?)
                    """,
                    (idempotency_key, lease_text, claim_token, now_text),
                )
                claimed = True
            elif row["status"] == "completed":
                claimed = False
            elif row["lease_until"] and row["lease_until"] > now_text:
                claimed = False
            else:
                connection.execute(
                    """
                    UPDATE check_claims
                    SET status = 'running', lease_until = ?, observation_id = NULL,
                        claim_token = ?, updated_at = ?
                    WHERE idempotency_key = ?
                    """,
                    (lease_text, claim_token, now_text, idempotency_key),
                )
                claimed = True

            connection.commit()
            return claimed
        except Exception:
            connection.rollback()
            raise

    def complete_check(
        self,
        idempotency_key: str,
        claim_token: str,
        observation_id: str,
    ) -> None:
        """Complete a check only if this caller still owns its claim."""

        with self._connection:
            cursor = self._connection.execute(
                """
                UPDATE check_claims
                SET status = 'completed', lease_until = NULL,
                    observation_id = ?, updated_at = ?
                WHERE idempotency_key = ? AND claim_token = ?
                """,
                (
                    observation_id,
                    datetime.now(timezone.utc).isoformat(),
                    idempotency_key,
                    claim_token,
                ),
            )
            if cursor.rowcount != 1:
                raise RuntimeError("batch claim ownership was lost")

    def release_check(self, idempotency_key: str, claim_token: str) -> None:
        """Release only the unfinished claim owned by this caller."""

        with self._connection:
            self._connection.execute(
                """
                DELETE FROM check_claims
                WHERE idempotency_key = ? AND status = 'running'
                    AND claim_token = ?
                """,
                (idempotency_key, claim_token),
            )

    def get_observation_by_idempotency_key(
        self,
        idempotency_key: str,
    ) -> Observation | None:
        """Return the already-persisted result for a batch target, if any."""

        row = self._connection.execute(
            "SELECT * FROM observations WHERE idempotency_key = ?",
            (idempotency_key,),
        ).fetchone()
        return self._to_observation(row) if row is not None else None

    def save_observation(self, observation: Observation) -> bool:
        """Save an observation once; duplicate IDs or idempotency keys are ignored."""

        with self._connection:
            cursor = self._connection.execute(
                """
                INSERT INTO observations (
                    id, target, check_type, outcome, observed_at,
                    duration_ms, status_code, final_url, redirect_location,
                    error_kind, attempts, retry_errors, idempotency_key
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT DO NOTHING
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
                    observation.attempts,
                    json.dumps(observation.retry_errors),
                    observation.idempotency_key,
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

    def list_diagnostics(self, observation_id: str) -> list[Diagnostic]:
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
            attempts=row["attempts"],
            retry_errors=tuple(json.loads(row["retry_errors"])),
            idempotency_key=row["idempotency_key"],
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
