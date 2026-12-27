# Changelog

## [1.300] - 2026-12-27

### Autonomous mission orchestration
- Added a Tranco-based target-list helper for generating a bounded 1,000-site (or smaller/larger up to 10,000) HTTPS availability test file.
- Added offline tests for Tranco CSV parsing and domain filtering.
- Added `run <file>` as the primary one-command workflow.
- Optimus coordinates Ironhide, Bumblebee, Ratchet, optional Jazz, Prowl, Perceptor, and Wheeljack, then prints a consolidated coloured final report.
- Nemotron Ultra optionally reviews a redacted aggregate summary when NVIDIA_API_KEY is configured. URL paths, query strings, credentials, and request bodies are excluded.
- Added direct one-shot invocation: `python main.py run targets.txt`.
- Expanded help into a complete command manual with examples and safety guidance.
- Added tests for mission routing, evidence redaction, and command documentation.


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
