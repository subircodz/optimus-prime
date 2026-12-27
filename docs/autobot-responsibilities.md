# Autobot Responsibilities

> Status: All eight Autobots have implemented, independently testable capabilities. Jazz requires the optional Playwright browser dependency.
> Scope: Initial specialist roster for Optimus Prime

## Core rule

Every Transformer (Autobot) has one primary responsibility, a defined input contract, and a defined output contract. Optimus Prime coordinates missions; specialists execute bounded work.

A Transformer must not become a general-purpose helper that quietly performs another Transformer's job. Shared behavior belongs in reusable services or engines, not duplicated inside each Autobot.

The character names provide the project's identity. The actual boundaries are engineering decisions and must remain understandable without knowing the Transformers universe.

## Initial specialist roster

| Transformer | Primary responsibility | Receives | Produces | Must not do |
|---|---|---|---|---|
| **Optimus Prime** | Mission orchestration and final decision routing | Operator request, mission state, specialist results | Mission plan, assignments, consolidated result | Perform low-level HTTP/browser checks or fabricate specialist findings |
| **Bumblebee** | HTTP website reconnaissance and availability checks | Validated target and monitoring policy | Availability, status, latency, redirect and transport observations | Browser automation, incident correlation, report formatting |
| **Jazz** | Browser investigation and evidence-backed root-cause assessment | Target, browser journey and linked monitoring evidence | Browser navigation, failed requests, console error categories, JavaScript exception types and qualified RCA assessments | Perform HTTP monitoring independently, invent backend causes, or claim certainty without evidence |
| **Ratchet** | Technical diagnostics and health interpretation | Raw monitoring/browser observations and diagnostic context | Structured failure classification, diagnostic notes, recovery indicators | Change the monitored system or claim unsupported root causes |
| **Ironhide** | Security and safety checks | Target configuration, network policy, observed security metadata | Security findings, policy violations, risk flags | Exploit targets, bypass safety policy, or perform remediation |
| **Prowl** | Incident correlation and investigation timelines | Persisted normalized observations and diagnostic findings | Candidate incidents, ordered timelines, correlations and explicitly unverified hypotheses | Make network requests, run browser checks, or declare causation from timing alone |
| **Wheeljack** | Engineering benchmark comparison | Named candidate benchmark samples in milliseconds | Sample count, median, p95, min/max, and a latency comparison | Execute arbitrary code or claim incomparable test runs are equivalent |
| **Perceptor** | Service metrics and latency anomaly signals | Normalized monitoring observations | Success/failure rates, error-kind counts, median/p95 latency, MAD, and outlier candidates | Make HTTP requests, forecast from one window, or claim causation from statistical correlation |

## Supporting components are not Transformers

Not every responsibility needs a character. These are shared platform components:

- **Report Engine:** formats validated observations and incident records into coloured console output, JSON evidence, and styled Excel workbooks.
- **Evidence Store:** persists observations and incident records.
- **Notification Service:** delivers configured alerts after policy checks.
- **Configuration and Policy:** owns target definitions, schedules, thresholds, and security rules.
- **Mission Dispatcher:** maps operator commands to application workflows. It is not the same thing as the Autobot coordinator.

Keeping these as platform services avoids inventing a Transformer for every utility.

## Mission flow

```text
                    OPERATOR
                       |
                       v
                 OPTIMUS PRIME
                Mission Coordinator
                       |
             Validate and plan mission
                       |
       +---------------+----------------+
       |               |                |
       v               v                v
   BUMBLEBEE          JAZZ           IRONHIDE
   HTTP checks     Browser checks   Security checks
       |               |                |
       +---------------+----------------+
                       |
                       v
                  EVIDENCE STORE
                       |
                       v
                    RATCHET
             Diagnostic classification
                       |
                       v
                    PROWL
          Correlation and incident timeline
                       |
                       v
                 REPORT ENGINE
                       |
                       v
                 OPTIMUS PRIME
              Consolidated result
```

Wheeljack analyzes recorded benchmark samples supplied as JSON and compares candidates by median and p95 latency. He does not execute arbitrary benchmark code. Perceptor analyzes serialized observations and reports deterministic metrics plus robust latency outlier candidates. Both capabilities are independently invokable through the CLI and mission interface.

The flow above is conceptual. The implementation may skip specialists when a mission does not require their capability. For example, a simple HTTP availability check does not need Jazz or Prowl.

## Contracts and boundaries

### Common Autobot interface

The existing abstract `Autobot.execute(mission) -> mission` interface is a useful starting point, but it is too broad to be the only contract forever. As implementation grows:

- Each specialist should expose a clear capability identifier.
- Input and output data should use typed, validated models.
- Specialists should return structured results rather than print directly to the terminal.
- A specialist should report errors as structured outcomes; it should not swallow failures.
- Specialists should not import or call one another directly.
- Optimus or an application-level workflow coordinates dependencies.
- Shared services such as storage, clocks, HTTP transports, and configuration are injected rather than created invisibly inside specialists.

Do not build a complex plugin framework yet. Start with explicit Python classes and a small registry. Add dynamic discovery only when there is a demonstrated need.

### Evidence integrity

All specialist findings must preserve their source:

- Bumblebee creates HTTP observations; Jazz creates browser observations and evidence-linked root-cause assessments.
- Ratchet creates deterministic technical classifications linked to observations.
- Prowl creates cross-target correlations and hypotheses linked to observation/diagnostic IDs.
- The Report Engine presents these records without changing their meaning.
- Optimus summarizes the result while preserving uncertainty.

A correlation is not causation. A hypothesis is not a confirmed root cause. No specialist may upgrade uncertainty merely to make a report sound decisive.

## Suggested package layout

This is the intended direction, not a demand to create every empty package immediately:

```text
src/
  autobots/
    base.py
    optimus/
      coordinator.py
    bumblebee/
      monitor.py
    jazz/
      browser_checks.py
    ratchet/
      diagnostics.py
    ironhide/
      security_checks.py
    prowl/
      incident_analysis.py
    wheeljack/
      integrations.py
  engines/
    http/
    browser/
    reporting/
    intelligence/
  core/
    mission.py
    mission_dispatcher.py
    registry.py
  models/
    observation.py
    diagnostic.py
    incident.py
```

Bumblebee's `monitor.py` now contains the first working specialist implementation, including HTTPX pooling, bounded concurrent missions, transient retry handling and retry evidence. Optimus Prime provides bounded batch delegation. The Evidence Store uses owner-token claims and unique idempotency keys so repeated or overlapping logical batches do not duplicate completed results. Shared target validation lives in `src/shared/target_validation.py`, outside the Autobot, because it is a reusable policy helper. The `report.py` and `validator.py` files under Bumblebee remain placeholders; report formatting belongs in the Report Engine and validation policy must not be duplicated inside Bumblebee.

## Implementation order

1. [x] Stabilize the initial mission model and specialist registry.
2. [x] Implement Optimus Prime's first mission coordinator.
3. [x] Implement Bumblebee's first real HTTP check and normalized observation.
4. [x] Implement the SQLite Evidence Store and history command.
5. [x] Implement Ratchet's deterministic HTTP diagnostic classification.
6. [x] Implement Prowl's initial deterministic candidate grouping and timelines.
7. [x] Implement Ironhide's initial target-safety gate before HTTP monitoring.
8. [x] Add Jazz's typed browser evidence contract and deterministic RCA assessment rules.
9. [x] Implement Jazz's Playwright browser adapter with per-request URL policy checks and a live investigation command.
10. Expand Ironhide's security checks before exposing arbitrary target monitoring.
11. [x] Implement Wheeljack's recorded benchmark comparison and CLI workflow.
12. [x] Implement Perceptor's service metrics, latency percentiles, anomaly signals, and CLI workflow.
13. [x] Add optional NVIDIA Nemotron Ultra evidence review, with explicit operator invocation and no autonomous remediation.


## Rules for adding another Transformer

Add a new specialist only when all are true:

1. The responsibility is distinct from existing specialists.
2. It has a stable input and output contract.
3. It can be tested independently.
4. It reduces coupling instead of adding another layer of indirection.
5. The system has a real use case for invoking it.

A roster of empty classes is not an architecture. Planned specialists must remain labelled as planned until they own working, independently tested behavior.
