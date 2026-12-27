# Roadmap

> Current version: 1.300
> Development status: early-stage local CLI release

## 1.300 - Autobot and intelligence release

**Status:** Implemented and merged to main; Ubuntu tests and Chromium smoke passed. Windows/macOS CI validation pending.

- [x] Eight distinct Autobot roles represented in the CLI.
- [x] Wheeljack recorded benchmark comparison with median and p95 reporting.
- [x] Perceptor deterministic service metrics and robust latency outlier signals.
- [x] Optional NVIDIA Nemotron Ultra evidence review.
- [x] Local environment configuration example and secret-safe defaults.
- [x] CLI commands and documentation for all three capabilities.
- [ ] Confirm GitHub Actions on the final release commit.
- [ ] Confirm live NVIDIA account access and model availability with the maintainer's key.
- [ ] Harden connection-time destination enforcement and redirect validation before any public service deployment.

## Security and reliability work still required

- [ ] Connection-time IP pinning or equivalent hardened outbound destination enforcement.
- [ ] Redirect-by-redirect destination validation.
- [ ] Network egress restrictions and independent SSRF security review.
- [ ] Retention and redaction policies for operational evidence.
- [ ] Evidence-linked screenshots and browser traces with sensitive-data redaction.
- [ ] Load testing with real controlled targets at 100, 500, and 1,000 targets.
- [ ] Cross-platform CI on Windows, macOS, and Linux.

## Future exploration

A hosted dashboard, API, notifications, authentication, distributed monitoring, and autonomous remediation are not part of 1.300. Any future multi-user service must be preceded by the security work above. AI-assisted investigation remains opt-in and advisory.
