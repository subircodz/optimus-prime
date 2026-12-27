# Changelog

## [1.300] - 2026-12-27

### Added
- Completed the eight-Autobot roster with Wheeljack benchmark comparison and Perceptor metrics/anomaly analysis.
- Added optional NVIDIA Nemotron Ultra integration through the OpenAI-compatible chat completions API.
- Added ai-review, perceptor, and wheeljack command handlers.
- Added local .env.example configuration; real credentials remain untracked.
- Added deterministic tests for Wheeljack, Perceptor, and the Nemotron client.

### Changed
- Updated the team roster, CLI help, README, and release notes to remove the planned status for Wheeljack and Perceptor.
- Kept AI review explicitly opt-in. No monitoring evidence is sent to NVIDIA automatically.
- Kept version string at 1.300.

### Security
- Retained the local-CLI-only security boundary. DNS rebinding is not fully prevented, so this is not a public multi-user URL-fetching service.
- Nemotron API credentials are read from environment configuration and must never be committed.
- Nemotron output is advisory and cannot trigger automatic remediation.

### Validation
- Ubuntu GitHub Actions: 102 passed, 1 skipped; Ruff passed; the separate Chromium browser smoke test passed.
- Windows and macOS validation was added to the CI matrix and is pending.
