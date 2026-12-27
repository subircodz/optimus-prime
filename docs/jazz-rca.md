# Jazz: Browser Investigation and Root-Cause Assessment

## Mission

Jazz owns browser-level investigation. Bumblebee checks HTTP availability. Jazz checks what a real browser experiences while loading the website and collecting its browser-visible evidence.

Jazz is not a root-cause oracle. It reports observed symptoms, evidence-backed mechanisms, probable causes, and unknowns. It must never invent access to backend logs or infrastructure telemetry.

## Current browser evidence

The optional Playwright adapter currently records:

- Main document navigation outcome and response status.
- Failed HTTP requests with method, sanitized URL, resource type, and response status or normalized error category.
- Browser console error counts by category.
- Uncaught JavaScript exception types.
- Browser version.
- Evidence IDs and UTC observation time.

It does not store page bodies, cookies, authorization headers, form values, local storage, session storage, or raw console messages.

The current collector does not yet capture screenshots, Playwright traces, full redirect chains, navigation timing metrics, or configured user-journey assertions. Those remain planned work.

## RCA rules currently implemented

| Evidence | Jazz assessment |
|---|---|
| TLS certificate validation failure | Evidence-backed TLS validation failure. The origin misconfiguration versus interception may remain unknown. |
| JavaScript or CSS resource returns 404 | Evidence-backed missing frontend asset. |
| Browser fetch or XHR request returns 5xx | Probable API dependency failure. Backend cause remains unknown. |
| Main document returns 5xx | Probable document server failure. Origin logs are needed for root cause. |
| Main document returns 4xx | Probable document route or access failure. |
| Uncaught JavaScript exception | Probable frontend runtime defect. User impact is stronger only when linked to a failed assertion. |
| HTTP check succeeds but browser navigation fails | Probable browser-only navigation or rendering issue. |
| Browser navigation fails without enough evidence | Unknown cause. |
| No classified browser failure | No browser-visible failure observed. This does not prove every feature is healthy. |

Every assessment includes a category, status, confidence, summary, evidence IDs, and alternative explanations.

## Specialist boundaries

1. Ironhide validates the initial target and each browser-request URL against the current local destination policy.
2. Bumblebee owns HTTP transport and availability observations.
3. Jazz owns browser collection and browser-visible RCA.
4. Ratchet owns deterministic HTTP failure classification.
5. Prowl owns cross-target correlation and candidate incident timelines.
6. Optimus Prime coordinates missions and consolidates findings.

Specialists exchange typed mission evidence. They do not directly invoke one another.

## Commands

Single target:

```text
investigate https://example.com
```

Batch monitoring with browser investigation for a bounded number of failures:

```text
monitor-batch targets.txt --workers 50 --retries 2 --timeout 10 --browser --browser-limit 20 --browser-workers 2
```

Jazz uses an optional Playwright dependency. Install it and Chromium with:

```bash
python -m pip install -e ".[browser]"
python -m playwright install chromium
```

Single-target evidence is saved as JSON under `reports/`. Batch RCA summaries are included in the Excel report.

## Safety limits

- Browser contexts are isolated and closed after each mission.
- Downloads are disabled.
- Service workers are blocked.
- HTTP requests are checked against the local URL policy before being continued.
- WebSocket egress is blocked.
- Browser concurrency is limited separately from HTTP concurrency.
- Browser request URLs are sanitized before they are stored.

The browser still resolves hostnames after policy validation. Connection-time destination pinning is not implemented, so DNS rebinding is not fully prevented. Request interception is not a substitute for network egress controls. Do not expose this browser collector as a public multi-user URL-fetching service.

## Known limitations and next steps

1. Add connection-time destination enforcement for browser and HTTP transports.
2. Capture bounded navigation timing and redirect metadata.
3. Add optional screenshots and Playwright traces with explicit redaction and retention controls.
4. Add configurable user-visible assertions for critical journeys.
5. Add local fixture sites for known frontend, API, TLS, and navigation failures.
6. Persist browser observations in the Evidence Store and link them to HTTP observations and Ratchet diagnostics.
7. Add origin logs, distributed traces, and deployment events only through explicit, authenticated integrations.

A browser-visible API 503 identifies the failing API dependency. It does not establish whether a database, application exception, upstream service, or overload caused that response. Jazz must say what evidence is missing.
