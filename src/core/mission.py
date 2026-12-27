"""Mission data passed between Optimus Prime and specialist Autobots."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(slots=True)
class Mission:
    """Represent one bounded task assigned to a specialist."""

    name: str
    assigned_to: str
    target: str
    status: str = "Pending"
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    started_at: datetime | None = None
    completed_at: datetime | None = None
    result: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
