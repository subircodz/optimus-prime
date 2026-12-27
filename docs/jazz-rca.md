# Jazz: Browser Investigation and Root-Cause Assessment

## Mission

Jazz owns browser-level investigation. Bumblebee answers whether an HTTP endpoint responds. Jazz investigates what a real browser experiences when loading and using the website.

Jazz is not a magical root-cause oracle. It collects browser evidence, identifies browser-visible failure mechanisms, and produces a root-cause assessment with traceable evidence and explicit uncertainty.

## Evidence Jazz collects

The optional Playwright browser adapter captures only the minimum required evidence:

- Navigation outcome, redirect chain, document response status and timing.
- DOM content-ready and load milestones.
- Failed requests, request method, sanitized URL, resource type and failure category.
- Response status and selected safe headers for relevant requests.
- JavaScript console errors and uncaught page exceptions.
- Failed resource loads, blocked scripts/stylesheets and mixed-content warnings.
- Configured user-visible assertions, such as a required heading, login form, or checkout control.
- Screenshots and a bounded Playwright trace when explicitly enabled.
- Browser/runtime version and check configuration so results are reproducible.

Do not capture cookies, authorization headers, passwords, form values, local storage, session storage, or full request/response bodies by default. Screenshots and traces may contain personal or confidential data and need retention controls and redaction before storage/export.

## How Jazz works with the other Autobots

1. Ironhide validates the target and browser navigation destinations against network-safety policy.
2. Bumblebee records HTTP-level availability and transport evidence.
3. Jazz opens the target in an isolated browser context and records browser-level evidence.
4. Ratchet classifies individual transport and browser symptoms using deterministic rules.
5. Jazz evaluates the browser evidence and linked Ratchet findings to produce a root-cause assessment.
6. Prowl correlates findings across targets and monitoring runs into candidate incidents.
7. Optimus presents the evidence, assessment, confidence and unresolved questions.

Specialists exchange typed evidence records. They do not call each other directly.

## Root-cause assessment contract

A Jazz assessment should contain:

- Stable finding ID and timestamp.
- Target and affected browser journey/check.
- Candidate cause category.
- Plain-language explanation.
- Evidence IDs and relevant trace/screenshot references.
- Contradicting evidence or alternative explanations.
- Confidence label with documented criteria.
- Status: evidence-backed, probable, or unknown.
- Recommended next diagnostic step, not an automatic repair.

### Example findings

| Browser evidence | Defensible assessment |
|---|---|
| Document returns 200, then an uncaught JavaScript exception prevents the configured page control from rendering | Browser-side JavaScript failure is evidence-backed for the observed broken interaction |
| Document loads, but a required API request returns 503 | The API dependency is failing; the backend root cause remains unknown |
| Main document succeeds, but a required JavaScript bundle returns 404 | Missing or incorrectly deployed frontend asset is a strong candidate |
| HTTP check succeeds but browser navigation times out | Browser-specific navigation/rendering issue; investigate blocked resources, script execution and page lifecycle |
| Certificate validation fails in the browser | TLS/certificate failure is evidence-backed; certificate misconfiguration versus interception may remain unresolved |
| Several unrelated sites fail at the same time | Prowl may identify a shared time correlation; it is not proof of a shared cause |

## What Jazz cannot know from an external browser alone

A browser cannot directly inspect private server logs, database health, origin CPU/memory, deployment events, internal service meshes, or cloud-provider control planes. If those systems are not connected as evidence sources, Jazz must say that the root cause is unknown or only probable.

A failed API request is an observed symptom. It does not prove why the API failed. A screenshot is useful evidence of user impact, not proof of the underlying backend defect.

## Safety and resource limits

- Use isolated browser contexts and close them after every mission.
- Apply strict navigation, total mission and per-request timeouts.
- Limit pages, tabs, redirects, downloads and total resource bytes.
- Revalidate every redirect and every browser-request destination.
- Block private, loopback, link-local and reserved destinations at connection time.
- Disable downloads and dangerous browser capabilities unless explicitly required.
- Bound browser worker count separately from HTTP worker count.
- Redact secrets and sensitive page data before persistence.
- Keep traces/screenshots on a short configurable retention period.

## Current implementation\n\nThe repository now includes an optional Playwright adapter, per-request URL policy checks, navigation status, failed request and response metadata, console error categories, uncaught JavaScript exception types, and deterministic RCA rules. The `investigate <url>` command runs a single browser investigation and saves sanitized JSON evidence under `reports/`. Batch monitoring can invoke Jazz for a bounded number of failed targets with `--browser`. Browser checks use a separate concurrency limit.\n\nConnection-time destination pinning is not implemented. Browser-side URL checks do not eliminate DNS rebinding risk. Do not expose the browser collector as a public URL-fetching service.\n\n## Implementation sequence

1. Add the typed RootCauseAssessment model and validation tests.
2. [x] Add an optional Playwright dependency and isolated browser adapter.
3. [x] Capture navigation, console, page exception and failed-request evidence.
4. [x] Add deterministic rules for common frontend and browser failure modes.
5. Link Jazz assessments to Bumblebee observations and Ratchet diagnostics.
6. Add safe screenshot/trace retention and redaction.
7. Add controlled tests using local fixture websites that simulate known failure modes.
8. Only after deterministic rules are reliable, consider an optional AI explanation layer. AI must cite evidence IDs and cannot invent telemetry.

Jazz's first release should aim to explain common browser-visible failures, not claim universal root-cause analysis.
