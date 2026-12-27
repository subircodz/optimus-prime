"""Security gate assessment for a monitoring target."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

SecuritySeverity = Literal["info", "warning"]


@dataclass(frozen=True, slots=True)
class SecurityAssessment:
    """Result of Ironhide's local target-safety policy check."""

    target: str
    allowed: bool
    rule_id: str
    severity: SecuritySeverity
    summary: str
    checked_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if self.checked_at.tzinfo is None or self.checked_at.utcoffset() is None:
            raise ValueError("checked_at must be timezone-aware")

    def to_dict(self) -> dict[str, str | bool]:
        return {
            "id": self.id,
            "target": self.target,
            "allowed": self.allowed,
            "rule_id": self.rule_id,
            "severity": self.severity,
            "summary": self.summary,
            "checked_at": self.checked_at.astimezone(timezone.utc).isoformat(),
        }

    @classmethod
    def from_dict(cls, values: dict[str, object]) -> "SecurityAssessment":
        return cls(
            id=str(values["id"]),
            target=str(values["target"]),
            allowed=bool(values["allowed"]),
            rule_id=str(values["rule_id"]),
            severity=values["severity"],  # type: ignore[arg-type]
            summary=str(values["summary"]),
            checked_at=datetime.fromisoformat(str(values["checked_at"])),
        )
