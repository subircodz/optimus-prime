"""Normalized, immutable observations produced by monitoring specialists."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

Outcome = Literal["success", "failure"]


@dataclass(frozen=True, slots=True)
class Observation:
    """One uniquely identified, timestamped result from a monitoring check."""

    target: str
    check_type: str
    outcome: Outcome
    observed_at: datetime
    duration_ms: float | None = None
    status_code: int | None = None
    final_url: str | None = None
    redirect_location: str | None = None
    error_kind: str | None = None
    id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        if self.duration_ms is not None and self.duration_ms < 0:
            raise ValueError("duration_ms cannot be negative")

    def to_dict(self) -> dict[str, str | float | int | None]:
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
        }
