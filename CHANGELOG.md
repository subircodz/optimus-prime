# Changelog

## [1.300] - Release candidate

### Added
- Live Jazz browser investigation through an optional Playwright adapter with per-request URL policy checks.
- Coloured Autobot team roster command with explicit implementation status and separated responsibilities.
- Styled Excel batch report with summary and failed-websites worksheets, retry evidence, Ratchet reasons, and optional Jazz RCA.
- Security policy, Code of Conduct, and public plus malformed test target fixtures.

### Changed
- Set package and command-center version to 1.300.
- Replaced default CSV batch output with an Excel workbook.


## [Unreleased]

### Added
- Normalized immutable HTTP observation model with unique IDs and UTC timestamps.
- Optimus Prime mission coordinator and case-insensitive specialist registry.
- Bumblebee's HTTPX transport, pooled connections, bounded concurrent mission execution, and transient retry policy.
- Resumable `monitor-batch` command with bounded workers, atomic owner-token SQLite claims, deterministic batch IDs, idempotent persistence, and Excel batch report export.
- Observation retry history and structured HTTPX error categories.
- Ratchet's deterministic HTTP diagnostic rules and evidence-linked diagnostic model.
- Prowl's first time-window incident correlation engine and CLI command.
- Ironhide's initial target-safety gate before HTTP monitoring, with bounded retries for transient DNS resolution failures and fail-closed behavior when resolution remains unavailable.
- Jazz's normalized browser evidence and root-cause assessment models, plus deterministic rules for missing frontend assets, failing APIs, TLS failures, JavaScript exceptions, and unknown causes.
- SQLite-backed Evidence Store for observations and diagnostics, plus CLI monitoring history command.
- Added `incidents` command to inspect candidate incident clusters.
- Initial target validation for HTTP(S), credentials, localhost, private/reserved IPs, and DNS results.
- Unit tests for observation serialization, monitoring outcomes, and target validation.
- Pytest and Ruff development dependencies.
- Colorama runtime dependency for the command-center interface.
- Local SQLite evidence persistence and a CLI history command.

### Changed
- Replaced simulated monitor output with actual HTTPX requests.
- Added bounded exponential backoff with jitter for transient network errors and selected retryable HTTP responses.
- Routed monitor missions through Optimus Prime and persisted the resulting observations.
- Disabled automatic redirect following until redirect destinations can be safely validated.
- Corrected invalid TOML syntax in project metadata.
- Updated the roadmap to reflect implemented monitoring work and remaining security limitations.

### Security
- Documented that current DNS validation is not a complete SSRF boundary and that the prototype must not be exposed as a public multi-user URL fetcher.
