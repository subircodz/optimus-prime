# Roadmap

> **Project:** Optimus Prime
> **Current Version:** v0.1.0
> **Development Status:** Private development

## Purpose

This roadmap defines the engineering milestones for Optimus Prime. Releases are earned through completed implementation, tests, documentation, and review. A planned feature is not considered complete merely because its design is documented.

## Versioning

Optimus Prime follows Semantic Versioning:

```text
MAJOR.MINOR.PATCH
```

## Release philosophy

A release requires:

- Milestone objectives implemented.
- Automated tests passing.
- Documentation updated.
- Code reviewed.
- Security and failure behavior considered.
- Changelog updated.

## v0.1.0 — Repository foundation

**Status:** Completed

- Repository initialization.
- Initial command-center prototype.
- Engineering standards and project philosophy.
- Initial architecture and roadmap.

## v0.2.0 — Core monitoring engine

**Status:** Planned

- Establish project configuration and logging.
- Define normalized monitoring observation model.
- Validate target URLs and supported schemes.
- Implement real HTTP availability checks.
- Capture status, duration, redirects, and structured failures.
- Replace simulated monitor output with actual measured results.
- Add deterministic unit tests using mocked transport responses.

## v0.3.0 — Observation storage and reporting foundation

**Status:** Planned

- Define a storage interface and initial local persistence.
- Store timestamped observations.
- Generate truthful console and JSON reports.
- Preserve observation identifiers and timestamps.
- Avoid storing credentials or response bodies by default.

## v0.4.0 — Browser automation

**Status:** Planned

- Introduce Playwright behind a browser adapter.
- Capture screenshots and browser-level observations.
- Support JavaScript-rendered checks.
- Keep browser lifecycle and failures isolated from HTTP monitoring.

## v0.5.0 — Website analysis

**Status:** Planned

- Broken link and image checks.
- Metadata and header inspection.
- Redirect analysis.
- Clear separation between failed checks and confirmed page defects.

## v0.6.0 — Advanced monitoring

**Status:** Planned

- TLS certificate observations.
- Domain information.
- Configurable retry strategies.
- Scheduled and concurrent checks.
- Revalidate network destinations and redirects to mitigate SSRF.

## v0.7.0 — Notifications

**Status:** Planned

- Configurable alert rules.
- Email notification adapter.
- Alert deduplication and failure summaries.
- No unsolicited or unbounded notification loops.

## v0.8.0 — Dashboard and API

**Status:** Planned

- REST API.
- Monitoring history.
- Dashboard for targets, observations, and reports.
- Authentication and authorization before multi-user exposure.

## v0.9.0 — Incident intelligence

**Status:** Planned; dependent on reliable monitoring and persistence

- Deterministic grouping of related observations.
- Incident lifecycle: open, ongoing, resolved.
- Evidence-linked incident timelines.
- Detection of repeated or simultaneous failures across configured checks.
- Investigation hypotheses with supporting and contradicting evidence.
- Explicit unknown/insufficient-evidence outcomes.
- Incident reports and optional notifications.
- Optional AI-assisted summaries only after deterministic outputs are reliable.
- No autonomous remediation or unapproved changes to monitored systems.

## v1.0.0 — First stable release

**Status:** Target

- Stable monitoring, storage, reporting, and incident workflows.
- Browser automation integrated where justified.
- Security review, including SSRF protections.
- Comprehensive automated tests.
- Documented installation and configuration.
- CI/CD and deployment guidance.
- Public release only after quality gates are met.

## Future exploration

Possible post-v1.0 areas include plugin architecture, distributed monitoring, multiple monitoring agents, multi-user operations, cloud deployment, and AI-assisted investigation. These remain exploratory and are not release commitments.

## Success criteria

Each release should improve reliability, maintainability, testability, security, documentation, or user experience.

## Roadmap maintenance

Review this roadmap when a milestone is completed, an architectural decision changes, or evidence from implementation changes priorities.
