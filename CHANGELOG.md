# Changelog

## [Unreleased]

### Added
- Normalized immutable HTTP observation model with unique IDs and UTC timestamps.
- Optimus Prime mission coordinator and case-insensitive specialist registry.
- Bumblebee's first real HTTP availability check.
- Initial target validation for HTTP(S), credentials, localhost, private/reserved IPs, and DNS results.
- Unit tests for observation serialization, monitoring outcomes, and target validation.
- Pytest and Ruff development dependencies.

### Changed
- Replaced simulated monitor output with an actual bounded HTTP request.
- Disabled automatic redirect following until redirect destinations can be safely validated.
- Corrected invalid TOML syntax in project metadata.
- Updated the roadmap to reflect implemented monitoring work and remaining security limitations.

### Security
- Documented that current DNS validation is not a complete SSRF boundary and that the prototype must not be exposed as a public multi-user URL fetcher.
