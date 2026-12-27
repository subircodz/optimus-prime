"""Structured diagnostic interpretation linked to one observation."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

Severity = Literal["info", "warning", "error"]


@dataclass(frozen=True, slots=True)
class Diagnostic:
    """A deterministic classification, not a confirmed root cause."""

    observation_id: str
    rule_id: str
    category: str
    severity: Severity
    summary: str
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if self.created_at.tzinfo is None or self.created_at.utcoffset() is None:
            raise ValueError("created_at must be timezone-aware")

    def to_dict(self) -> dict[str, str]:
        """Return a JSON-friendly representation."""

        return {
            "id": self.id,
            "observation_id": self.observation_id,
            "rule_id": self.rule_id,
            "category": self.category,
            "severity": self.severity,
            "summary": self.summary,
            "created_at": self.created_at.astimezone(timezone.utc).isoformat(),
        }

    @classmethod
    def from_dict(cls, values: dict[str, object]) -> "Diagnostic":
        """Rebuild a diagnostic from its serialized mission result."""

        return cls(
            id=str(values["id"]),
            observation_id=str(values["observation_id"]),
            rule_id=str(values["rule_id"]),
            category=str(values["category"]),
            severity=values["severity"],  # type: ignore[arg-type]
            summary=str(values["summary"]),
            created_at=datetime.fromisoformat(str(values["created_at"])),
        )
