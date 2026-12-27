"""Evidence-linked root-cause assessment produced by Jazz."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

AssessmentStatus = Literal["evidence_backed", "probable", "unknown"]
Confidence = Literal["high", "medium", "low"]


@dataclass(frozen=True, slots=True)
class RootCauseAssessment:
    """A qualified explanation, never stronger than its linked evidence."""

    browser_observation_id: str
    category: str
    status: AssessmentStatus
    confidence: Confidence
    summary: str
    evidence_ids: tuple[str, ...]
    alternatives: tuple[str, ...] = ()
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if self.created_at.tzinfo is None or self.created_at.utcoffset() is None:
            raise ValueError("created_at must be timezone-aware")
        if self.browser_observation_id not in self.evidence_ids:
            raise ValueError("assessment must cite its browser observation")

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "browser_observation_id": self.browser_observation_id,
            "category": self.category,
            "status": self.status,
            "confidence": self.confidence,
            "summary": self.summary,
            "evidence_ids": list(self.evidence_ids),
            "alternatives": list(self.alternatives),
            "created_at": self.created_at.astimezone(timezone.utc).isoformat(),
        }

    @classmethod
    def from_dict(cls, values: dict[str, object]) -> "RootCauseAssessment":
        return cls(
            id=str(values["id"]),
            browser_observation_id=str(values["browser_observation_id"]),
            category=str(values["category"]),
            status=values["status"],  # type: ignore[arg-type]
            confidence=values["confidence"],  # type: ignore[arg-type]
            summary=str(values["summary"]),
            evidence_ids=tuple(str(item) for item in values["evidence_ids"]),
            alternatives=tuple(str(item) for item in values.get("alternatives", [])),
            created_at=datetime.fromisoformat(str(values["created_at"])),
        )
