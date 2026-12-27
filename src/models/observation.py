"""Normalized, immutable observations produced by monitoring specialists."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal, Mapping, cast
from uuid import uuid4

Outcome = Literal["success", "failure"]


@dataclass(frozen=True, slots=True)
class Observation:
    """One timestamped check result, including bounded retry history."""

    target: str
    check_type: str
    outcome: Outcome
    observed_at: datetime
    duration_ms: float | None = None
    status_code: int | None = None
    final_url: str | None = None
    redirect_location: str | None = None
    error_kind: str | None = None
    attempts: int = 1
    retry_errors: tuple[str, ...] = ()
    idempotency_key: str | None = None
    id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        if self.duration_ms is not None and self.duration_ms < 0:
            raise ValueError("duration_ms cannot be negative")
        if self.attempts < 1:
            raise ValueError("attempts must be at least 1")
        if len(self.retry_errors) > self.attempts - 1:
            raise ValueError("retry_errors cannot exceed the number of retries")

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-friendly representation with a UTC timestamp."""

        return {
            "id": self.id,
            "target": self.target,
            "check_type": self.check_type,
            "outcome": self.outcome,
            "observed_at": self.observed_at.astimezone(timezone.utc).isoformat(),
            "duration_ms": self.duration_ms,
            "status_code": self.status_code,
            "final_url": self.final_url,
            "redirect_location": self.redirect_location,
            "error_kind": self.error_kind,
            "attempts": self.attempts,
            "retry_errors": list(self.retry_errors),
            "idempotency_key": self.idempotency_key,
        }

    @classmethod
    def from_dict(cls, values: Mapping[str, object]) -> "Observation":
        """Rebuild an observation from its serialized mission result."""

        duration = values.get("duration_ms")
        status_code = values.get("status_code")
        retry_errors = values.get("retry_errors", [])
        return cls(
            id=str(values["id"]),
            target=str(values["target"]),
            check_type=str(values["check_type"]),
            outcome=cast(Outcome, str(values["outcome"])),
            observed_at=datetime.fromisoformat(str(values["observed_at"])),
            duration_ms=float(duration) if duration is not None else None,
            status_code=int(status_code) if status_code is not None else None,
            final_url=(
                str(values["final_url"])
                if values.get("final_url") is not None
                else None
            ),
            redirect_location=(
                str(values["redirect_location"])
                if values.get("redirect_location") is not None
                else None
            ),
            error_kind=(
                str(values["error_kind"])
                if values.get("error_kind") is not None
                else None
            ),
            attempts=int(values.get("attempts", 1)),
            retry_errors=tuple(str(item) for item in retry_errors),
            idempotency_key=(
                str(values["idempotency_key"])
                if values.get("idempotency_key") is not None
                else None
            ),
        )
