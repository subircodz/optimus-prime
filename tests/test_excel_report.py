from datetime import datetime, timezone

from openpyxl import load_workbook

from src.models.observation import Observation
from src.reports.excel import write_batch_report


def test_excel_report_contains_failed_target_and_ratchet_reason(tmp_path):
    failed = Observation(
        target="https://example.com",
        check_type="http",
        outcome="failure",
        observed_at=datetime.now(timezone.utc),
        error_kind="connect_error",
        attempts=3,
        retry_errors=("connect_error", "connect_error"),
    )
    output = write_batch_report(tmp_path / "failed-sites.xlsx", [failed])

    workbook = load_workbook(output, read_only=True)
    summary = workbook["Summary"]
    failures = workbook["Failed Websites"]

    assert summary["B2"].value == 1
    assert summary["B4"].value == 1
    assert failures.max_row == 2
    assert failures["A2"].value == "https://example.com"
    assert failures["C2"].value == "connect_error"
    assert "could not establish a connection" in failures["D2"].value
    assert failures["E2"].value == 3
    assert failures["F2"].value == "connect_error, connect_error"
    workbook.close()


def test_excel_report_includes_jazz_rca_when_available(tmp_path):
    failed = Observation(
        target="https://example.com",
        check_type="http",
        outcome="failure",
        observed_at=datetime.now(timezone.utc),
        error_kind="http_error",
        status_code=503,
    )
    output = write_batch_report(
        tmp_path / "rca.xlsx",
        [failed],
        {
            failed.id: {
                "summary": "The API dependency returned HTTP 503.",
                "status": "probable",
                "confidence": "medium",
                "evidence_ids": "browser-id, http-id",
            }
        },
    )
    workbook = load_workbook(output, read_only=True)
    sheet = workbook["Failed Websites"]
    assert sheet["I2"].value == "not_run"
    assert sheet["J2"].value == "The API dependency returned HTTP 503."
    assert sheet["K2"].value == "probable"
    assert sheet["L2"].value == "medium"
    assert sheet["N2"].value is None
    workbook.close()


def test_excel_report_neutralizes_formula_like_target_text(tmp_path):
    malformed = Observation(
        target='=HYPERLINK("https://example.invalid")',
        check_type="http",
        outcome="failure",
        observed_at=datetime.now(timezone.utc),
        error_kind="invalid_target",
    )
    output = write_batch_report(tmp_path / "safe.xlsx", [malformed])
    workbook = load_workbook(output, read_only=False)
    cell = workbook["Failed Websites"]["A2"]
    assert cell.data_type == "s"
    assert cell.value.startswith("'=")
    workbook.close()
