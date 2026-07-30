"""
Optimus Prime
Mission Model

Defines a mission assigned by Optimus Prime to an Autobot.

A mission contains only data.
It does not perform any business logic.
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(slots=True)
class Mission:
    """
    Represents a mission within the Command Center.
    """

    name: str
    assigned_to: str
    target: str

    status: str = "Pending"

    created_at: datetime = field(
        default_factory=datetime.now
    )

    started_at: datetime | None = None

    completed_at: datetime | None = None

    result: dict = field(default_factory=dict)

    error: str | None = None