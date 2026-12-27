"""Styled Excel reports for batch monitoring results."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Mapping, Sequence

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from src.autobots.ratchet import Ratchet
from src.models.observation import Observation


def _safe_excel_value(value: object) -> object:
    """Prevent untrusted text from being interpreted as an Excel formula."""

    if isinstance(value, str) and value.lstrip(" \\t\\r").startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def write_batch_report(
    output_path: Path,
    observations: Sequence[Observation],
    jazz_findings: Mapping[str, Mapping[str, str]] | None = None,
) -> Path:
    """Write a summary and actionable failed-target worksheet."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    failed = [item for item in observations if item.outcome == "failure"]
    ratchet = Ratchet()
    findings = jazz_findings or {}

    workbook = Workbook()
    summary = workbook.active
    summary.title = "Summary"
    summary.append(["OPTIMUS PRIME", "BATCH MONITORING REPORT"])
    summary.append(["Total targets", len(observations)])
    summary.append(["Responding", len(observations) - len(failed)])
    summary.append(["Failed", len(failed)])
    summary.append(["Generated (UTC)", datetime.now(timezone.utc).isoformat()])
    summary.append([])
    summary.append(["Failure category", "Count"])
    categories: dict[str, int] = {}
    for item in failed:
        category = item.error_kind or "unknown"
        categories[category] = categories.get(category, 0) + 1
    for category, count in sorted(categories.items()):
        summary.append([category, count])

    sheet = workbook.create_sheet("Failed Websites")
    headers = [
        "Target URL",
        "HTTP Status",
        "Final Error",
        "Ratchet Reason",
        "Attempts",
        "Earlier Retry Failures",
        "Duration (ms)",
        "Final URL",
        "RCA Category",
        "Jazz RCA",
        "RCA Status",
        "RCA Confidence",
        "Evidence IDs",
        "Jazz Evidence File",
    ]
    sheet.append(headers)
    for item in failed:
        diagnosis = ratchet.diagnose(item)
        jazz = findings.get(item.id, {})
        sheet.append([_safe_excel_value(value) for value in [
            item.target,
            item.status_code,
            item.error_kind or "unknown",
            diagnosis.summary,
            item.attempts,
            ", ".join(item.retry_errors) or "None",
            round(item.duration_ms, 2) if item.duration_ms is not None else None,
            item.final_url,
            jazz.get("category", "not_run"),
            jazz.get("summary", "Not run. Use investigate or enable browser checks."),
            jazz.get("status", "not_run"),
            jazz.get("confidence", "not_run"),
            jazz.get("evidence_ids", ""),
            jazz.get("evidence_file", ""),
        ]])
        cell = sheet.cell(sheet.max_row, 1)
        if item.target.startswith(("https://", "http://")):
            cell.hyperlink = item.target
            cell.style = "Hyperlink"

    title_fill = PatternFill("solid", fgColor="172554")
    header_fill = PatternFill("solid", fgColor="1D4ED8")
    failed_fill = PatternFill("solid", fgColor="FEE2E2")
    white_bold = Font(color="FFFFFF", bold=True)
    for row in summary.iter_rows(min_row=1, max_row=1):
        for cell in row:
            cell.fill = title_fill
            cell.font = Font(color="FFFFFF", bold=True, size=14)
    for cell in summary[7]:
        cell.fill = header_fill
        cell.font = white_bold
    for cell in sheet[1]:
        cell.fill = header_fill
        cell.font = white_bold
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if cell.column in {2, 3, 5}:
                cell.fill = failed_fill

    summary.column_dimensions["A"].width = 28
    summary.column_dimensions["B"].width = 48
    widths = [42, 14, 24, 72, 12, 34, 16, 42, 24, 72, 18, 18, 38, 42]
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    summary.freeze_panes = "A2"
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_view.showGridLines = False
    summary.sheet_view.showGridLines = False

    workbook.save(output_path)
    return output_path
