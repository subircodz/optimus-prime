# Changelog

## [Unreleased]

### Added
- Normalized immutable HTTP observation model with unique IDs and UTC timestamps.
- Optimus Prime mission coordinator and case-insensitive specialist registry.
- Bumblebee's first real HTTP availability check.
- Ratchet's deterministic HTTP diagnostic rules and evidence-linked diagnostic model.
- Prowl's first time-window incident correlation engine and CLI command.
- Ironhide's initial target-safety gate before HTTP monitoring.
- SQLite-backed Evidence Store for observations and diagnostics, plus CLI monitoring history command.
- Added `incidents` command to inspect candidate incident clusters.
- Initial target validation for HTTP(S), credentials, localhost, private/reserved IPs, and DNS results.
- Unit tests for observation serialization, monitoring outcomes, and target validation.
- Pytest and Ruff development dependencies.
- Colorama runtime dependency for the command-center interface.
- Local SQLite evidence persistence and a CLI history command.

### Changed
- Replaced simulated monitor output with an actual bounded HTTP request.
- Routed monitor missions through Optimus Prime and persisted the resulting observations.
- Disabled automatic redirect following until redirect destinations can be safely validated.
- Corrected invalid TOML syntax in project metadata.
- Updated the roadmap to reflect implemented monitoring work and remaining security limitations.

### Security
- Documented that current DNS validation is not a complete SSRF boundary and that the prototype must not be exposed as a public multi-user URL fetcher.
