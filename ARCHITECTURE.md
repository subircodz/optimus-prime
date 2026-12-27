# Architecture

> **Current Version:** v0.1.0
> **Status:** Active foundation development

## Purpose

This document defines the system boundaries and intended evolution of Optimus Prime. It is an architectural direction, not a claim that every component already exists.

Optimus Prime is a website monitoring and operational intelligence platform. Optimus coordinates missions; specialist Autobots perform bounded tasks; shared engines and infrastructure handle reusable technical capabilities.

## Architectural principles

- One primary responsibility per Transformer.
- Deterministic monitoring and analysis at the core.
- Explicit, typed data contracts between components.
- Evidence separated from interpretation.
- Specialists do not call one another directly.
- Composition over unnecessary inheritance.
- Testability and safe defaults by design.
- AI is optional and must not be a source of fabricated monitoring facts.

## Autobot responsibility model

| Transformer | Owns | Does not own |
|---|---|---|
| Optimus Prime | Mission planning, specialist assignment, result consolidation | Low-level monitoring or browser operations |
| Bumblebee | HTTP availability and monitoring observations | Browser automation or incident correlation |
| Jazz | Browser investigation, browser-visible failure analysis, and evidence-backed RCA assessments | HTTP monitoring or unsupported backend root-cause claims |
| Ratchet | Technical diagnostics and failure classification | System remediation or unsupported root-cause claims |
| Ironhide | Security checks and network-safety policy enforcement | Exploitation or unapproved remediation |
| Prowl | Deterministic event correlation, incident lifecycle, evidence timelines, hypotheses | Network requests or browser checks |
| Wheeljack | Isolated engineering experiments and integrations | Production mission orchestration |

These are distinct responsibilities, not a requirement to invoke every Autobot for every request. A simple availability check may need Bumblebee only. A browser journey needs Jazz. Prowl is useful only after there are observations to correlate.

The Report Engine, Evidence Store, configuration, notification service, and transport adapters are shared platform components, not Transformers. Full role definitions and the proposed package layout are in [docs/autobot-responsibilities.md](docs/autobot-responsibilities.md).

## High-level architecture

```text
                         Operator
                            |
                            v
                  Optimus Prime
                 Mission Coordinator
                            |
              +-------------+-------------+
              |             |             |
              v             v             v
          Bumblebee       Jazz         Ironhide
          HTTP checks   Browser checks  Security
              |             |             |
              +-------------+-------------+
                            |
                            v
                      Evidence Store
                            |
                            v
                         Ratchet
                      Diagnostics
                            |
                            v
                          Prowl
                 Incident Intelligence
                            |
                            v
                 Report Engine / Alerts
                            |
                            v
                    Optimus Prime
                 Consolidated result

       Wheeljack: isolated adapter/integration engineering
```

## Layer responsibilities

### User interfaces

CLI, dashboard, REST API, and scheduled execution are entry points. They validate user input and pass application requests to the application layer. They do not contain monitoring or incident-analysis logic.

### Optimus Prime and application layer

Optimus plans and coordinates a mission. The application layer validates the request, selects the required specialists, supplies dependencies, persists outputs, and handles errors. Optimus should not duplicate the specialists' domain logic.

The existing `MissionDispatcher` maps CLI commands to command handlers. It is not the Autobot registry or the mission coordinator. Keep command routing distinct from specialist assignment.

### Bumblebee: HTTP monitoring

Collects website-level observations using HTTPX pooled connections and bounded concurrent missions. The batch CLI limits concurrent workers and connection count, retries selected transient failures with exponential backoff and jitter, and records attempt history. Observations from batch runs carry idempotency keys and are persisted behind atomic SQLite claims. Collects measurements such as:

- Reachability and HTTP status.
- Request duration and timeout outcomes.
- Redirect chain and final URL.
- Selected response metadata.
- Later: TLS certificate and domain observations.

Bumblebee produces normalized observations. It does not decide why a failure occurred.

### Jazz: browser checks

Performs checks requiring browser behavior, including JavaScript-rendered content, navigation, user-visible interactions, console errors, uncaught page exceptions, failed resource/API requests, and selected screenshots/traces. Jazz uses an isolated browser adapter and emits normalized observations plus qualified root-cause assessments linked to evidence. Jazz may identify browser-visible causes when directly supported, but cannot infer private backend causes from a browser symptom alone. It does not replace Bumblebee's HTTP-level checks. See [Jazz RCA design](docs/jazz-rca.md).

### Ratchet: diagnostics

Consumes observations and produces structured technical classifications, such as timeout, DNS resolution failure, TLS validation error, HTTP server error, or browser navigation failure. Diagnostic interpretations must link to their source observations and preserve uncertainty.

### Ironhide: security and safety

Owns security-oriented checks and enforcement of network safety policy. This includes target validation, safe redirect handling, TLS metadata checks, and protections against SSRF. Ironhide must not exploit targets or perform remediation.

### Prowl: incident intelligence

Consumes persisted observations and diagnostic findings and applies deterministic, explainable rules to:

1. Group related failures into candidate incidents.
2. Track incident state and affected targets/checks.
3. Construct timestamped evidence timelines.
4. Identify patterns such as repeated timeouts or simultaneous failures across configured targets.
5. Generate investigation hypotheses with explicit supporting and contradicting evidence.

Prowl must distinguish:

- **Observation:** a directly recorded measurement or event.
- **Correlation:** a detected relationship between observations.
- **Hypothesis:** a possible explanation that remains unconfirmed.

A shared timestamp or simultaneous outage is not, by itself, proof of a common root cause. If evidence is insufficient, the cause remains unknown. Prowl does not make network requests, own browser sessions, or execute remediation.

### Wheeljack: engineering and integrations

Owns isolated engineering experiments and integration prototypes. Work is developed behind documented interfaces and reviewed before becoming part of production workflows. Wheeljack is not invoked in routine monitoring missions.

### Shared platform components

- **Evidence Store:** persists observations, diagnostics, and incident records.
- **Report Engine:** formats validated records for console, JSON, CSV, HTML, and later other export formats.
- **Configuration and Policy:** owns targets, schedules, thresholds, and security rules.
- **Notification Service:** delivers configured alerts with deduplication and rate limits.
- **Transport adapters:** provide HTTP and browser capabilities to the appropriate specialist.

These components should be injected into specialists rather than recreated independently inside each Autobot.

## Core data contracts

The first implementation should establish stable, serializable models.

### Observation

An observation should include:

- Unique identifier.
- Target identifier and check type.
- UTC timestamp.
- Outcome/status.
- Measured duration when available.
- HTTP status and final URL when applicable.
- Structured error category when a check fails.
- Source/check metadata needed to interpret the result.

Store only the minimum response data required for monitoring. Do not persist secrets or full response bodies by default.

### Diagnostic

A diagnostic should include:

- Unique identifier and source observation identifiers.
- A stable error/failure category.
- Explanation of the classification rule.
- Relevant supporting metadata.
- Explicit uncertainty where classification is incomplete.

### Incident

An incident should include:

- Unique identifier.
- Lifecycle state (for example: open, ongoing, resolved).
- First-seen and last-seen timestamps.
- Affected targets/checks.
- Linked observation and diagnostic identifiers.
- A concise summary derived from evidence.

### Hypothesis

A hypothesis should include:

- A plain-language possible explanation.
- Supporting observation/diagnostic identifiers.
- Contradicting evidence identifiers, if any.
- Confidence label or score with documented meaning.
- Explicit status such as unverified.

A hypothesis is not a root-cause declaration. A specialist must never imply stronger certainty than the evidence supports.

## Data flow

```text
Mission Request
      |
      v
Optimus plans specialist tasks
      |
      +----> Bumblebee / Jazz / Ironhide
      |                 |
      |                 v
      |           Observations
      |                 |
      |                 v
      |             Evidence Store
      |                 |
      |                 v
      |              Ratchet
      |                 |
      |                 v
      |               Prowl
      |                 |
      +-----------------+
                        v
                 Report Engine
                        |
                        v
                Optimus consolidates
```

## Network safety

Any feature that fetches a user-supplied URL must account for SSRF. Before production or multi-user exposure:

- Allow only supported schemes, normally HTTP and HTTPS.
- Reject loopback, private, link-local, multicast, and otherwise reserved IP ranges.
- Resolve and validate DNS results before connecting.
- Revalidate every redirect destination.
- Defend against DNS rebinding and address changes between validation and connection.
- Apply connection/read timeouts, response-size limits, and redirect limits.
- Avoid forwarding credentials across origins.
- Never expose arbitrary internal network access through the monitoring interface.

The current prototype is not a hardened public monitoring service.

## HTTP client strategy

The repository currently contains an initial synchronous adapter based on `requests`. The application and monitoring layers should depend on a small transport interface rather than on the library directly. The adapter can then be migrated to HTTPX after its sync/async behavior, lifecycle, timeout model, and tests are understood. Do not introduce async complexity before there is a concrete concurrency requirement.

## Testing strategy

- Unit-test each specialist independently with controlled input/output fixtures.
- Test the mission coordinator with stub specialists.
- Test data models and deterministic correlation rules.
- Use controlled fixtures for timeout, HTTP error, redirect, and recovery sequences.
- Test incident opening, continued activity, resolution, and duplicate suppression.
- Verify every diagnostic/hypothesis cites its source evidence.
- Test URL validation and redirect safety.
- Keep network-dependent tests separate from deterministic unit tests.

## Current implementation boundary

The repository currently has a command-center prototype, a case-insensitive Autobot registry, an Optimus Prime mission coordinator, Bumblebee's HTTP availability check, Ratchet's deterministic diagnostic rules, and Prowl's first time-window incident correlation. The `monitor` command routes a target-safety mission through Optimus Prime to Ironhide first. Only an approved target proceeds to Bumblebee for HTTP monitoring, then to Ratchet for diagnosis. The `incidents` command routes recent stored observations through Optimus Prime to Prowl. Bumblebee returns an immutable, uniquely identified, timezone-aware observation; Ratchet returns a diagnostic linked to that observation ID without claiming a root cause. The CLI persists both records in a local SQLite Evidence Store with a foreign-key relationship and provides a history command that displays the saved diagnosis. The URL validation remains a local-prototype safeguard, not a complete SSRF boundary, because DNS is resolved again by the HTTP client at connection time. Jazz browser checks, full Ironhide security coverage, full Prowl incident lifecycle/resolution tracking, production-grade egress enforcement, and exportable reporting remain unimplemented. Ironhide, Bumblebee, Ratchet, and Prowl currently have initial working specialist capabilities.

## Guiding principle

Optimus Prime should make operational conditions easier to understand, not make unsupported claims sound authoritative. A trustworthy unknown is better than a confident guess.
