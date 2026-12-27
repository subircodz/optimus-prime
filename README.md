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

## The Autobot team

Optimus Prime is the mission coordinator. Specialist Transformers own separate responsibilities and communicate through explicit data contracts.

| Transformer | Responsibility |
|---|---|
| **Optimus Prime** | Plans missions, assigns specialists, and consolidates results |
| **Bumblebee** | HTTP availability and website monitoring |
| **Jazz** | Browser-based page, rendering, and interaction checks |
| **Ratchet** | Technical diagnostics and failure classification |
| **Ironhide** | Security and network-safety checks |
| **Prowl** | Incident correlation, timelines, and evidence-linked hypotheses |
| **Wheeljack** | Engineering experiments and isolated integrations |

The Report Engine, Evidence Store, configuration, and notification service are shared platform components, not additional Transformers. A specialist is invoked only when a mission needs its capability. See [Autobot Responsibilities](docs/autobot-responsibilities.md) for boundaries, data contracts, and the proposed package layout.

## Product direction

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
Operator
   |
   v
Optimus Prime (Mission Coordinator)
   |
   +------ Bumblebee: HTTP checks
   +------ Jazz: browser checks
   +------ Ironhide: security checks
                 |
                 v
           Evidence Store
                 |
                 v
       Ratchet: diagnostics
                 |
                 v
       Prowl: incident analysis
                 |
                 v
      Report Engine / Notifications
                 |
                 v
       Optimus Prime: final result

Wheeljack: isolated engineering and integration work
```

This is the intended responsibility model, not a claim that these specialists are already implemented. See [ARCHITECTURE.md](ARCHITECTURE.md) for system boundaries.

## Engineering principles

- Engineering before feature count.
- Every Transformer has one primary responsibility.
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

The production monitoring pipeline and incident intelligence engine are **not implemented yet**. The next implementation milestone is a small, testable monitoring observation model, followed by real HTTP checks and evidence persistence. Specialist roles will be implemented incrementally; no empty class roster will be presented as working functionality.

## Roadmap and design

- [ROADMAP.md](ROADMAP.md) — release milestones.
- [ARCHITECTURE.md](ARCHITECTURE.md) — system boundaries and data flow.
- [Autobot Responsibilities](docs/autobot-responsibilities.md) — dedicated Transformer roles.
- [Incident Intelligence design](docs/incident-intelligence.md) — observation, incident, correlation, hypothesis, and testing contracts.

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
