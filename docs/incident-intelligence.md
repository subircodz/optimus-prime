# Incident Intelligence

> Status: Design specification
> Target milestone: v0.9.0, after monitoring and persistence are reliable

## Purpose

Incident Intelligence turns a sequence of monitoring observations into an investigation record. It helps an operator understand what failed, when it failed, what else changed around the same time, and what evidence is still missing.

It is not a magical root-cause detector. It must never present temporal coincidence as causation.

## Scope

The first version will:

- Group related failed checks into candidate incidents.
- Track when an incident first appeared, continued, and recovered.
- Link every timeline entry to source observations.
- Identify patterns across configured targets.
- Produce investigation leads labelled as hypotheses.
- State clearly when evidence is insufficient.

It will not:

- Probe arbitrary infrastructure beyond configured checks.
- Execute commands on monitored systems.
- Change DNS, deploy code, restart services, or perform remediation.
- Claim a definitive root cause based only on matching timestamps.
- Require an LLM to produce correct incident state.

## Data vocabulary

### Observation

An immutable record of one check result. It should have a unique ID, target ID, check type, UTC timestamp, outcome, duration where available, and structured protocol/error details.

### Incident

A lifecycle record that groups related observations. The initial lifecycle is:

```text
OPEN -> ONGOING -> RESOLVED
```

A later failed observation may reopen or create a new incident according to documented deduplication rules. The implementation must make that policy explicit and test it.

### Correlation

A deterministic relationship between observations based on documented rules, such as the same target failing repeatedly within a configured window or several monitored targets failing in a narrow time range.

Correlation means "these events may be related." It does not mean "this event caused the other."

### Hypothesis

A possible explanation generated from the available evidence. Every hypothesis must list:

- Supporting observation IDs.
- Contradicting observation IDs, when available.
- The rule or reasoning that generated it.
- An unverified status.
- A confidence label whose meaning is documented.

If the platform lacks supporting telemetry, the correct output is "cause unknown" or "insufficient evidence."

## Suggested first domain model

Keep the first models small and serializable. Avoid adding database-specific fields to domain objects.

```python
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

Outcome = Literal["success", "failure", "degraded"]

@dataclass(frozen=True, slots=True)
class Observation:
    id: str
    target_id: str
    check_type: str
    observed_at: datetime
    outcome: Outcome
    duration_ms: float | None = None
    status_code: int | None = None
    error_kind: str | None = None
```

This is an illustrative contract, not implemented production code. Validate that timestamps are timezone-aware and normalized to UTC before persistence. Expand the model only when a real check requires additional fields.

Incident and hypothesis models should be introduced after the observation contract is implemented and reviewed.

## Correlation rules: first iteration

Start with transparent rules, not machine learning.

1. Repeated failures for the same target/check within a configured time window can belong to one incident.
2. A successful check after a failure can contribute recovery evidence, but resolution policy should require a configurable number of consecutive successes to avoid flapping.
3. Simultaneous failures across targets can create a shared-time-window correlation group. Do not infer a shared dependency without dependency telemetry.
4. Late-arriving observations must be handled using their observation timestamps, not merely insertion order.
5. Duplicate observations must not create duplicate timeline entries.

All time windows and thresholds must be configuration, not hidden constants.

## Example investigation output

**Observed facts**
- Target A returned HTTP 503 in three consecutive checks.
- Target B timed out during an overlapping window.
- Both targets later returned successful responses.

**Correlation**
- The failures overlapped in time.

**Investigation hypothesis**
- A shared upstream dependency may be involved.

**Evidence gap**
- No upstream dependency telemetry is available. The hypothesis is unconfirmed.

**Conclusion**
- Both targets recovered. Root cause remains unknown.

The example is illustrative, not a real monitoring result.

## Testing requirements

- Failure sequence opens one incident.
- Continued failures update the same incident.
- Recovery follows the configured success threshold.
- Repeated success does not create incidents.
- Duplicate observations are idempotent.
- Out-of-order observations produce a correctly ordered timeline.
- Unrelated targets do not get merged without a documented correlation rule.
- Every hypothesis references existing evidence.
- No rule labels a hypothesis as a confirmed root cause.
- Timezone and daylight-saving edge cases are covered.

## Security and privacy

Incident records should store references to observations rather than copying entire HTTP responses. Redact authorization headers, cookies, query secrets, and other sensitive values. Apply retention limits to stored observations and reports.

## Integration boundary

Monitoring and browser engines create observations. The storage layer persists them. Incident Intelligence reads observations and writes incident records. Reporting and notifications consume those records.

Incident Intelligence must not own HTTP clients, browser sessions, or UI code. AI-assisted summarization, if added later, receives only the minimum redacted incident evidence and cannot alter source observations or execute remediation.
