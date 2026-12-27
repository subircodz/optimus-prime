# Architecture

> **Current Version:** v0.1.0
> **Status:** Foundation and architecture/prototype stage

## Purpose

This document defines the system boundaries and intended evolution of Optimus Prime. It is an architectural direction, not a claim that every component already exists.

Optimus Prime is a website monitoring and operational intelligence platform. Its core responsibility is to collect reliable observations about configured websites and help operators investigate related failures without confusing correlation with causation.

## Architectural principles

- Single responsibility, high cohesion, and loose coupling.
- Deterministic monitoring and analysis at the core.
- Explicit data contracts between components.
- Evidence separated from interpretation.
- Composition over unnecessary inheritance.
- Testability and safe defaults by design.
- AI is optional and must not be a source of fabricated monitoring facts.

## High-level architecture

```text
                         Operator
                            |
               CLI / Dashboard / REST API
                            |
                    Application Layer
                            |
          +-----------------+------------------+
          |                 |                  |
          v                 v                  v
    Monitoring Engine  Browser Engine     Report Engine
          |                 |                  ^
          v                 v                  |
     HTTP Adapter      Browser Adapter          |
          |                 |                  |
          +-------- Normalized Observations ---+
                            |
                            v
                 Incident Intelligence
                 - event correlation
                 - incident lifecycle
                 - evidence timeline
                 - investigation hypotheses
                            |
                            v
                      Evidence Store
                            |
                            v
                 Reports / Notifications
```

## Layer responsibilities

### User interfaces

CLI, dashboard, REST API, and scheduled execution are entry points. They validate user input and pass application requests to the application layer. They do not contain monitoring or incident-analysis logic.

### Application layer

Coordinates workflows, selects configured checks, invokes engines, persists results, and handles error propagation. It should orchestrate components rather than reimplement their business rules.

### Monitoring engine

Collects website-level observations such as:

- Reachability and HTTP status.
- Request duration and timeout outcomes.
- Redirect chain and final URL.
- Selected response metadata.
- Later: TLS certificate and domain observations.

The engine produces normalized observations. It does not decide why a failure occurred.

### Browser engine

Performs checks that require browser behavior, including JavaScript-rendered content, screenshots, and user-visible page checks. Browser observations use the same normalized event contract where practical.

### Incident intelligence

Consumes stored observations and applies deterministic, explainable rules to:

1. Group related failures into candidate incidents.
2. Track incident state and affected targets/checks.
3. Construct a timestamped evidence timeline.
4. Identify patterns such as repeated timeouts or simultaneous failures across configured targets.
5. Generate investigation hypotheses with explicit supporting and contradicting evidence.

This component must distinguish three concepts:

- **Observation:** a directly recorded measurement or event.
- **Correlation:** a detected relationship between observations.
- **Hypothesis:** a possible explanation that remains unconfirmed.

A shared timestamp or simultaneous outage is not, by itself, proof of a common root cause. If the collected data is insufficient, the result must say that the cause is unknown.

Incident intelligence must not make network requests, modify monitored systems, or execute remediation. Those responsibilities, if ever introduced, require separate permissions, audit trails, and explicit operator approval.

### Report engine

Formats observations and incident records for console, JSON, CSV, HTML, and later other export formats. Reports must preserve timestamps, source observations, and uncertainty labels.

### Infrastructure

Provides configuration, logging, persistence, clock/time handling, and notification adapters. Sensitive headers, tokens, cookies, and response bodies must be redacted or excluded by default.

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

### Incident

An incident should include:

- Unique identifier.
- Lifecycle state (for example: open, ongoing, resolved).
- First-seen and last-seen timestamps.
- Affected targets/checks.
- Linked observation identifiers.
- A concise summary derived from evidence.

### Hypothesis

A hypothesis should include:

- A plain-language possible explanation.
- Supporting observation identifiers.
- Contradicting observation identifiers, if any.
- Confidence label or score with documented meaning.
- Explicit status such as unverified.

A hypothesis is not a root-cause declaration. Only independent, sufficiently strong evidence can justify stronger language.

## Data flow

```text
Configured Check
      |
      v
Monitoring / Browser Engine
      |
      v
Normalized Observation
      |
      v
Validation and Persistence
      |
      +---------------------> Observation Report
      |
      v
Incident Correlation
      |
      v
Incident + Timeline + Hypotheses
      |
      v
Investigation Report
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

- Unit-test data models and deterministic correlation rules.
- Use controlled fixtures for timeout, HTTP error, redirect, and recovery sequences.
- Test incident opening, continued activity, resolution, and duplicate suppression.
- Verify that hypotheses cite their evidence and never become confirmed root causes automatically.
- Test URL validation and redirect safety.
- Keep network-dependent tests separate from deterministic unit tests.

## Current implementation boundary

The repository currently has a command-center prototype, a simulated monitor command, a basic `requests` HTTP adapter, and foundational mission abstractions. The full monitoring pipeline, persistent observation store, browser engine, incident intelligence, and production reporting are not yet implemented.

## Guiding principle

Optimus Prime should make operational conditions easier to understand, not make unsupported claims sound authoritative. A trustworthy unknown is better than a confident guess.
