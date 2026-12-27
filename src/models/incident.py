"""Candidate incident assembled from time-correlated observations."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

IncidentState = Literal["candidate"]
HypothesisStatus = Literal["unverified"]


@dataclass(frozen=True, slots=True)
class Incident:
    """A time-window correlation, not a confirmed shared root cause."""

    first_seen: datetime
    last_seen: datetime
    affected_targets: tuple[str, ...]
    observation_ids: tuple[str, ...]
    timeline: tuple[dict[str, str | int | None], ...]
    correlation_rule: str
    hypothesis: str
    state: IncidentState = "candidate"
    hypothesis_status: HypothesisStatus = "unverified"
    id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if self.first_seen.tzinfo is None or self.first_seen.utcoffset() is None:
            raise ValueError("first_seen must be timezone-aware")
        if self.last_seen.tzinfo is None or self.last_seen.utcoffset() is None:
            raise ValueError("last_seen must be timezone-aware")
        if self.last_seen < self.first_seen:
            raise ValueError("last_seen cannot be earlier than first_seen")

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-friendly candidate incident record."""

        return {
            "id": self.id,
            "state": self.state,
            "first_seen": self.first_seen.astimezone(timezone.utc).isoformat(),
            "last_seen": self.last_seen.astimezone(timezone.utc).isoformat(),
            "affected_targets": list(self.affected_targets),
            "observation_ids": list(self.observation_ids),
            "timeline": [dict(item) for item in self.timeline],
            "correlation_rule": self.correlation_rule,
            "hypothesis": self.hypothesis,
            "hypothesis_status": self.hypothesis_status,
        }
