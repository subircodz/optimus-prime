# 🤖 Optimus Prime

> **Website Monitoring & Operational Intelligence Platform**

Optimus Prime is a modular Python project for website monitoring and evidence-based operational investigation. Optimus coordinates missions; specialist Autobots own separate responsibilities.

## The Autobot team

| Transformer | Responsibility |
|---|---|
| **Optimus Prime** | Mission planning, specialist assignment, result consolidation |
| **Bumblebee** | HTTP availability and website monitoring |
| **Jazz** | Browser investigation and evidence-backed root-cause assessment |
| **Ratchet** | Deterministic HTTP failure classification and evidence-linked diagnostics |
| **Ironhide** | Security checks and network-safety policy |
| **Prowl** | Incident correlation, timelines, and evidence-linked hypotheses |
| **Wheeljack** | Engineering experiments and isolated integrations |

The Report Engine, Evidence Store, configuration, and notification service are shared platform components, not Transformers. See [Autobot Responsibilities](docs/autobot-responsibilities.md).

## What works now

The first working mission path is implemented: Optimus Prime routes work to dedicated specialists through the registry.

**Ironhide**
- Runs the local target-safety policy before an HTTP request is allowed.
- Blocks unsupported schemes, credentialed URLs, localhost/private/reserved targets, and hostnames resolving to non-public addresses.
- Retries transient DNS lookup failures a bounded number of times, then fails closed without making an HTTP request.
- Reports the policy rule and explicitly warns that this is not production-grade SSRF protection.

**Bumblebee**
- Uses HTTPX with pooled connections and a configurable connection limit.
- Runs bounded concurrent checks through `monitor-batch`, with 50 workers by default and a hard cap of 200.
- Retries transient connection, timeout, protocol and selected HTTP status failures with bounded exponential backoff and jitter.
- Records the final error category, attempt count and earlier retry failures.
- Does not follow redirects or download response bodies.
- Ignores ambient HTTP proxy environment variables.

**Ratchet**
- Classifies healthy responses, redirects, HTTP errors, timeouts, connection failures, and rejected targets using deterministic rules.
- Links each diagnosis to the source observation and avoids unsupported root-cause claims.

**Evidence Store**
- Saves observations and diagnostics in a local SQLite database.
- Redacts URL query values and exception text from stored monitoring results.

**Jazz (initial RCA rules, browser collector not yet connected)**
- Interprets normalized browser evidence and produces qualified root-cause assessments.
- Identifies evidence-backed missing frontend assets and TLS failures, probable API failures and browser navigation issues, and unknown causes when evidence is insufficient.
- Does not claim private backend root causes from browser symptoms alone.

**Prowl**
- Groups failures into candidate incidents using a bounded time window.
- Produces evidence-linked timelines and unverified hypotheses.
- Does not claim that correlated failures share a root cause.

The `history [url]` command displays saved checks and diagnoses. The `incidents` command asks Prowl to analyze recent stored failures. `monitor-batch targets.txt` runs a resumable batch of URLs.
- Includes unit tests for missions, specialist delegation, observations, HTTP transport, storage, and target validation.

Run a check from the command center:

```bash
python main.py
```

Then enter:

```text
monitor https://Example.com/Status
monitor-batch targets.txt --workers 50 --retries 2 --timeout 10 --output report.csv
history
history https://Example.com/Status
incidents
```

Put one URL per line in `targets.txt` (blank lines and `#` comments are ignored). The default batch ID is derived from the unique target list and retry/timeout settings, so rerunning the same logical batch skips completed checks. Supply a new `--batch-id` to intentionally start a fresh logical run. A CSV report containing every target, final error, attempt count and retry history is written to the selected output path (or a default batch-named file). SQLite stores observations, retry history, diagnoses and atomic check claims in `~/.optimus-prime/evidence.sqlite3` by default. Set `OPTIMUS_DATA_DIR` to use another data directory.

Install dependencies:

```bash
python -m pip install -e ".[dev]"
```

Run tests:

```bash
python -m pytest
```

## Important security limitation

The current target validation is defence in depth for a local CLI prototype, **not a complete SSRF boundary**. DNS is checked before the request, but the HTTP client resolves the hostname again when connecting, so DNS rebinding is not fully prevented. The transport ignores ambient proxy environment variables. Redirects are disabled to avoid silently following a redirect to an unvalidated destination.

Do not expose this prototype as a public, multi-user URL-fetching service. A production service needs connection-time IP pinning or an equivalent hardened transport, redirect-by-redirect validation, egress controls, authentication, rate limits, and audit logging.

## Product direction

1. **Bumblebee:** reliable HTTP monitoring and normalized observations.
2. **Evidence Store:** persistence and history.
3. **Ratchet:** deterministic technical diagnostics.
4. **Jazz:** browser-based checks and evidence-backed root-cause assessments through a separate browser adapter.
5. **Prowl:** candidate incident correlation and evidence timelines.
6. **Ironhide:** stronger security policy and security-oriented checks.
7. **Wheeljack:** integrations and engineering experiments.
8. **Optimus Prime:** mission orchestration and consolidated reports.

The initial Prowl correlation capability is deliberately limited. Full incident lifecycle tracking, recovery rules, and richer dependency-aware analysis will come only after more reliable telemetry is available. Correlation will never be presented as proof of root cause.

## Project status

The project is in active foundation development. Optimus Prime delegates target safety checks to Ironhide, HTTP monitoring to Bumblebee, technical classification to Ratchet, and time-window incident analysis to Prowl. Observations and linked diagnoses are stored locally; `history` displays them and `incidents` groups recent failures into candidate incidents. Jazz's Playwright browser collector and live browser investigation, deeper Ratchet diagnostics, full incident lifecycle and resolution tracking, production-grade SSRF protection beyond the initial local gate, and notifications are still planned.

## Documentation

- [Architecture](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Autobot Responsibilities](docs/autobot-responsibilities.md)
- [Incident Intelligence Design](docs/incident-intelligence.md)
- [Jazz Browser RCA Design](docs/jazz-rca.md)
- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)

## License

MIT. See [LICENSE](LICENSE).

## Author

**Subir Sutradhar**
