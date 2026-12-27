"""Normalized browser evidence collected by Jazz's browser adapter."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal, Mapping
from uuid import uuid4

NavigationOutcome = Literal["success", "failure"]


@dataclass(frozen=True, slots=True)
class BrowserRequestFailure:
    """Sanitized metadata for one failed browser network request."""

    url: str
    method: str
    resource_type: str
    status_code: int | None = None
    error_category: str | None = None

    def to_dict(self) -> dict[str, str | int | None]:
        return {
            "url": self.url,
            "method": self.method,
            "resource_type": self.resource_type,
            "status_code": self.status_code,
            "error_category": self.error_category,
        }

    @classmethod
    def from_dict(cls, values: Mapping[str, object]) -> "BrowserRequestFailure":
        status = values.get("status_code")
        return cls(
            url=str(values["url"]),
            method=str(values.get("method", "GET")),
            resource_type=str(values.get("resource_type", "other")),
            status_code=int(status) if status is not None else None,
            error_category=(
                str(values["error_category"])
                if values.get("error_category") is not None
                else None
            ),
        )


@dataclass(frozen=True, slots=True)
class BrowserObservation:
    """One browser journey result with privacy-minimized failure evidence."""

    target: str
    observed_at: datetime
    navigation_outcome: NavigationOutcome
    document_status: int | None = None
    navigation_error_category: str | None = None
    console_error_categories: tuple[str, ...] = ()
    page_exception_categories: tuple[str, ...] = ()
    failed_requests: tuple[BrowserRequestFailure, ...] = ()
    failed_assertions: tuple[str, ...] = ()
    browser_version: str | None = None
    id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        if self.document_status is not None and not 100 <= self.document_status <= 599:
            raise ValueError("document_status must be a valid HTTP status code")

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "target": self.target,
            "observed_at": self.observed_at.astimezone(timezone.utc).isoformat(),
            "navigation_outcome": self.navigation_outcome,
            "document_status": self.document_status,
            "navigation_error_category": self.navigation_error_category,
            "console_error_categories": list(self.console_error_categories),
            "page_exception_categories": list(self.page_exception_categories),
            "failed_requests": [item.to_dict() for item in self.failed_requests],
            "failed_assertions": list(self.failed_assertions),
            "browser_version": self.browser_version,
        }

    @classmethod
    def from_dict(cls, values: Mapping[str, object]) -> "BrowserObservation":
        status = values.get("document_status")
        raw_requests = values.get("failed_requests", [])
        return cls(
            id=str(values["id"]),
            target=str(values["target"]),
            observed_at=datetime.fromisoformat(str(values["observed_at"])),
            navigation_outcome=str(values["navigation_outcome"]),  # type: ignore[arg-type]
            document_status=int(status) if status is not None else None,
            navigation_error_category=(
                str(values["navigation_error_category"])
                if values.get("navigation_error_category") is not None
                else None
            ),
            console_error_categories=tuple(
                str(item) for item in values.get("console_error_categories", [])
            ),
            page_exception_categories=tuple(
                str(item) for item in values.get("page_exception_categories", [])
            ),
            failed_requests=tuple(
                BrowserRequestFailure.from_dict(item)
                for item in raw_requests
                if isinstance(item, Mapping)
            ),
            failed_assertions=tuple(
                str(item) for item in values.get("failed_assertions", [])
            ),
            browser_version=(
                str(values["browser_version"])
                if values.get("browser_version") is not None
                else None
            ),
        )
