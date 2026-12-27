# Roadmap

> Current version: v1.300
> Development status: active foundation development

## v0.1.0 - Repository foundation

**Status:** Completed

- Initial command-center prototype.
- Mission and Autobot abstractions.
- Architecture, engineering standards, and documentation.

## v0.2.0 - Core monitoring engine

**Status:** In progress

- [x] Repair project metadata and declare runtime/development dependencies.
- [x] Define normalized, immutable HTTP observation model.
- [x] Add specialist registry and Optimus Prime's first mission delegation workflow.
- [x] Use timezone-aware UTC mission timestamps.
- [x] Implement Bumblebee's first real HTTP availability check.
- [x] Add Ratchet's first deterministic HTTP diagnostic rules and evidence-linked output.
- [x] Add bounded request timeout and structured failure categories.
- [x] Disable automatic redirects until each destination can be safely revalidated.
- [x] Add initial URL validation for schemes, credentials, local/private addresses, and DNS results.
- [x] Add Ironhide's first target-safety gate before Bumblebee can make an HTTP request.
- [x] Add unit tests for observations, monitoring outcomes, and target validation.
- [x] Run and verify the unit test suite in GitHub Actions.
- [ ] Add robust connection-time destination enforcement before public exposure.
- [x] Add bounded exponential retry policy for transient DNS preflight, HTTPX transport failures and retryable HTTP statuses.
- [x] Add bounded concurrent mission execution and HTTPX connection pooling.
- [x] Add resumable batch runs with atomic SQLite claims and idempotent result persistence.

## v0.3.0 - Observation storage and reporting

**Status:** In progress

- [x] SQLite evidence store for immutable monitoring observations.
- [x] Timestamped observation history and CLI `history` command.
- [x] Stable observation identifiers and parameterized history queries.
- [x] Persist Ratchet diagnoses with foreign-key links to source observations.
- [x] Add Prowl's first time-window candidate correlation and `incidents` command.
- [x] Exportable styled Excel batch reports with failure reasons and retry evidence.
- [x] JSON evidence export for single-target Jazz investigations.
- [x] Persist retry attempt history and per-target batch idempotency keys.
- [ ] Retention and redaction policies.

## v0.4.0 - Browser automation and RCA

**Status:** In progress

- [x] Typed browser observation and root-cause assessment contracts.
- [x] Jazz's first deterministic evidence-based RCA rules and tests.
- [x] Jazz browser adapter using Playwright with request destination policy checks.
- [x] JavaScript-rendered page navigation checks.
- [x] Capture console error categories, uncaught page exception types, failed network requests, and response status metadata.
- Evidence-linked screenshots and browser traces with sensitive-data redaction.
- Jazz root-cause assessments with supporting/contradicting evidence and explicit confidence/unknown states.
- [x] Browser observations normalized to the shared contract.

## v0.5.0 - Website analysis

**Status:** Planned

- Broken link and image checks.
- Metadata and response-header inspection.
- Redirect analysis with destination validation.

## v0.6.0 - Advanced monitoring

**Status:** Planned

- TLS certificate observations.
- Domain information.
- Configurable scheduling and retry profiles.
- Tune concurrency and connection pools using load tests at 100, 500 and 1,000 targets.
- Robust network destination enforcement.

## v0.7.0 - Diagnostics and security

**Status:** Planned

- Expand Ratchet's deterministic failure classification beyond the initial HTTP rules.
- Expand Ironhide's security checks beyond the initial local target-safety gate.
- Evidence-linked diagnostic records.

## v0.8.0 - Dashboard, API, and notifications

**Status:** Planned

- REST API and dashboard.
- Configurable notifications and alert deduplication.
- Authentication and authorization before multi-user exposure.

## v0.9.0 - Incident intelligence

**Status:** Planned; depends on reliable monitoring and persistence

- Prowl deterministic event correlation.
- Incident lifecycle and evidence-linked timelines.
- Investigation hypotheses with supporting and contradicting evidence.
- Explicit unknown/insufficient-evidence outcomes.
- Optional AI-assisted summaries only after deterministic outputs are reliable.
- No autonomous remediation.

## v1.0.0 - First stable release

**Status:** Target

- Stable monitoring, storage, browser checks, diagnostics, reporting, and incident workflows.
- Security review, including SSRF protections.
- Comprehensive automated tests.
- Installation, configuration, deployment, and operator documentation.
- CI/CD and release process.

## Future exploration

Distributed monitoring, plugin architecture, multiple agents, multi-user operations, and AI-assisted investigation remain exploratory.
