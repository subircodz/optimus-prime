# 🤖 Optimus Prime

> **Website Monitoring & Operational Intelligence Platform**
>
> *"Freedom is the right of all websites to remain available."*

<p align="center">
    <img src="https://img.shields.io/badge/Status-Architecture%20%26%20Prototype-blue" alt="Status">
    <img src="https://img.shields.io/badge/Version-v0.1.0-orange" alt="Version">
    <img src="https://img.shields.io/badge/Platform-Python%203.11%2B-blue" alt="Platform">
</p>

<p align="center">
    <img src="assets/banners/optimus.png" alt="Optimus Prime">
</p>

---

## Overview

**Optimus Prime** is a long-term Python engineering project evolving into a modular website monitoring and operational intelligence platform.

It is designed to do more than report whether a website is up or down. Over time, it will collect trustworthy monitoring observations, identify related failures, build incident timelines, and help an operator investigate what the available evidence does and does not establish.

The project is currently in its **repository foundation and architecture/prototype stage**. The repository contains an interactive command-center prototype and an initial HTTP client, but the production monitoring, incident analysis, persistence, and reporting workflows are not yet implemented. The current monitor command is a simulation and its displayed results must not be treated as real measurements.

## Product direction

Optimus Prime will grow through four cooperating capabilities:

1. **Website monitoring** — collect HTTP availability, status, latency, redirect, and later TLS observations.
2. **Browser checks** — use browser automation for checks that require JavaScript rendering or page interaction.
3. **Incident intelligence** — correlate observations over time, identify affected checks, build evidence-based timelines, and present investigation leads.
4. **Reporting** — turn verified observations and incident records into readable console and exportable reports.

The incident intelligence layer is deliberately evidence-first:

- An observation is a recorded measurement, not an explanation.
- A correlation is a relationship inferred from observations, not proof of causation.
- A hypothesis is a possible explanation and must be labelled with its supporting and contradicting evidence.
- An unknown cause stays unknown. The software must not manufacture certainty.
- AI-assisted summaries may be added later as an optional interface over collected evidence. They will not replace deterministic checks or silently execute remediation.

## Planned architecture

```text
CLI / Dashboard / API / Scheduler
              |
              v
      Application Layer
              |
      +-------+---------+
      |       |         |
      v       v         v
 Monitoring Browser  Reporting
   Engine   Engine    Engine
      |       |         ^
      v       v         |
 Network / Browser     |
   Adapters             |
      |                 |
      +------ Observations
                 |
                 v
        Incident Intelligence
        - correlation
        - timelines
        - hypotheses
                 |
                 v
          Evidence Store
                 |
                 v
        Reports / Notifications
```

The incident layer consumes normalized observations. It should not make HTTP requests itself, own browser sessions, or depend on a particular user interface.

## Engineering principles

- Engineering before feature count.
- Small modules with explicit responsibilities.
- Deterministic behavior for core monitoring and correlation.
- Evidence separated from interpretation.
- Tests for success, failure, and edge cases.
- Configuration instead of hardcoded runtime behavior.
- Safe defaults for network access and data handling.
- Documentation updated alongside implementation.

## Current repository state

The repository includes:

- A command-center UI prototype.
- A simulated monitor command (not a real monitoring result).
- An initial synchronous HTTP adapter using `requests`.
- Foundational mission and Autobot abstractions.
- Architecture, roadmap, and engineering documentation.

The production monitoring pipeline and incident intelligence engine are **not implemented yet**. The next implementation milestone is a small, testable monitoring observation model, followed by deterministic incident grouping and timeline construction.

## Roadmap and design

- [ROADMAP.md](ROADMAP.md) — release milestones.
- [ARCHITECTURE.md](ARCHITECTURE.md) — system boundaries and data flow.
- [Incident Intelligence design](docs/incident-intelligence.md) — observation, incident, correlation, hypothesis, and testing contracts.

The first implementation milestone remains reliable website monitoring. Incident intelligence will be introduced incrementally after real observations can be collected and stored. It will not be built on simulated data.

## Security considerations

A monitoring service makes outbound network requests on behalf of its operator. Before exposing monitoring to untrusted users or accepting arbitrary targets, the implementation must defend against server-side request forgery (SSRF), including loopback/private/link-local destinations, unsafe redirects, and DNS resolution changes. Credentials and sensitive response data must not be written to logs or reports by default.

## Development

Python 3.11 or newer is the intended baseline. Dependency installation and executable workflows will be documented as the implementation becomes runnable.

The current repository is under private development. See [CONTRIBUTING.md](CONTRIBUTING.md) for project conventions.

## License

MIT. See [LICENSE](LICENSE).

## Author

**Subir Sutradhar**

Built as a long-term Python engineering project focused on maintainable software, practical monitoring, and evidence-based operational investigation.
