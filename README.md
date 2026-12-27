# Optimus Prime

**Website Monitoring and Operational Intelligence Platform**

Version: **1.300**

Optimus Prime is a modular Python CLI for concurrent website monitoring, evidence collection, browser investigation, and incident analysis. Optimus coordinates work. Each Autobot owns one responsibility.

## Autobot team

| Autobot | Emoji | Single responsibility | Implementation |
|---|---|---|---|
| Optimus Prime | 🚛 | Mission orchestration and result consolidation | Active |
| Ironhide | 🛡️ | URL safety policy and outbound target validation | Active |
| Bumblebee | 🐝 | HTTP transport, availability checks, retries, and concurrency | Active |
| Ratchet | ⚙️ | HTTP failure classification and technical diagnostics | Active |
| Jazz | 🎷 | Browser inspection, frontend evidence, and qualified RCA | Active, optional browser dependency |
| Prowl | 🚓 | Cross-target incident correlation and timelines | Active |
| Wheeljack | 🔧 | Isolated experiments and integration prototypes | Planned |
| Perceptor | 🧠 | Metrics, trend analysis, and anomaly detection | Planned |

Optimus coordinates. It does not perform specialist work. Specialists do not call one another directly. Shared capabilities such as storage, Excel generation, terminal rendering, and configuration remain platform services.

See [Autobot Responsibilities](docs/autobot-responsibilities.md) for input and output boundaries.

## Features

- HTTP monitoring with HTTPX connection pooling.
- Bounded concurrent batches, with a default of 50 workers and a hard cap of 200.
- Bounded retries for transient DNS, transport, timeout, and selected HTTP status failures.
- Structured final error category, attempts, and retry history.
- SQLite evidence storage with resumable, idempotent batch claims.
- Ratchet diagnostic classification.
- Jazz browser inspection using Playwright, with failed request, TLS, JavaScript, and console evidence.
- Jazz RCA assessments with evidence references, confidence, alternatives, and explicit unknown states.
- Prowl time-window incident correlation.
- Coloured terminal output with a distinct emoji for each Autobot.
- Styled Excel workbook with a summary sheet and a failed-websites sheet.

## Requirements

- Python 3.11 or newer.
- Windows, macOS, or Linux.
- Chromium is required only for Jazz browser investigation.

## Install

Clone the repository and install the core project:

```bash
git clone https://github.com/subircodz/optimus-prime.git
cd optimus-prime
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

### Enable Jazz browser investigation

Install the optional browser dependency and Chromium:

```bash
python -m pip install -e ".[browser]"
python -m playwright install chromium
```

The standard HTTP monitor does not require Playwright. If the browser dependency or Chromium is missing, Jazz reports the setup requirement instead of pretending an investigation ran.

## Start the command center

```bash
python main.py
```

Available commands:

| Command | Purpose |
|---|---|
| `help` | List commands |
| `version` | Show version 1.300 |
| `team` | Show every Autobot, its role, and implementation status |
| `status` | Show platform status |
| `monitor <url>` | Run one secured HTTP check |
| `monitor-batch <file>` | Run a bounded concurrent batch and write an Excel report |
| `investigate <url>` | Run Jazz's live browser inspection and RCA |
| `history [url]` | Show saved HTTP observations |
| `incidents` | Ask Prowl to correlate recent failures |
| `clear` | Clear the terminal |
| `exit` | Shut down the command center |

## Batch monitoring and Excel output

Create a UTF-8 text file with one URL per line. Blank lines and lines beginning with `#` are ignored. Duplicate normalized targets are removed.

```text
monitor-batch targets.txt --workers 50 --retries 2 --timeout 10
```

The default report is `optimus-batch-<batch-id>.xlsx` in the current directory.

Choose a report path:

```text
monitor-batch targets.txt --workers 50 --retries 2 --timeout 10 --output reports/results.xlsx
```

The workbook contains:

- **Summary:** total, responding, failed, generation time, and failure category counts.
- **Failed Websites:** target URL, HTTP status, final error, Ratchet reason, attempt count, earlier retry failures, duration, final URL, and Jazz RCA fields when browser checks are enabled.

Enable Jazz for failed targets:

```text
monitor-batch targets.txt --workers 50 --retries 2 --timeout 10 --browser --browser-limit 20 --browser-workers 2 --output reports/results.xlsx
```

Jazz investigates at most 20 failed targets in this example. Browser concurrency is separately limited to 2. The browser limit and worker limit are configurable. Browser checks are optional because a Chromium session is more resource intensive than an HTTP request.

Rerunning the same logical batch skips completed checks. Supply a new batch ID to intentionally start a fresh run:

```text
monitor-batch targets.txt --batch-id planned-maintenance-check
```

## Jazz browser investigation

Run Jazz against one target:

```text
investigate https://example.com
```

Jazz records browser navigation status, failed requests, response codes, console error categories, uncaught JavaScript exception types, and browser version. It then produces a qualified RCA assessment.

Jazz does not claim to know an internal backend cause from a browser symptom alone. For example, an API returning HTTP 503 identifies a failing dependency. Server logs, traces, or database telemetry are needed to determine why that API failed.

A JSON copy of each single-target Jazz investigation is saved under `reports/`. Batch RCA summaries are included in the Excel report. Detailed sanitized browser observations and assessments are also saved to `reports/jazz-batch-<batch-id>.json`, and the workbook links to that evidence file.

## Retry policy

| Failure | Behaviour |
|---|---|
| Connect errors, timeouts, DNS lookup failures | Bounded retry |
| Remote protocol and transient network errors | Bounded retry |
| HTTP 408, 425, 429, 500, 502, 503, 504 | Bounded retry |
| HTTP 404 and other ordinary 4xx responses | No retry |
| Invalid URL or blocked destination | No request |
| TLS validation failure | No retry |

Retries use bounded exponential backoff with jitter. The final result states the final error and preserves earlier retry categories.

## Data and reports

SQLite evidence is stored under `~/.optimus-prime/evidence.sqlite3` by default. Set `OPTIMUS_DATA_DIR` to select another directory.

Generated Excel and Jazz JSON reports may contain website URLs and operational metadata. Treat them as sensitive operational data and do not commit real monitoring output to a public repository.

## Test targets

A starter list of public status endpoints, timeout behavior, malformed URLs, unsupported schemes, and local or reserved targets is available in [examples/targets.txt](examples/targets.txt).

Run it with low concurrency:

```text
monitor-batch examples/targets.txt --workers 10 --retries 2 --timeout 5 --output reports/test-results.xlsx
```

Read [examples/README.md](examples/README.md) before running it. Only monitor websites you own or are authorized to test.

## Development

Run tests and lint:

```bash
python -m pytest
ruff check .
```

Install browser support for manual Jazz checks:

```bash
python -m pip install -e ".[browser]"
python -m playwright install chromium
```

## Security status

This is a local CLI foundation, not a production-safe public URL-fetching service. Ironhide checks destinations before requests, but the HTTP client and browser resolve hostnames again at connection time. DNS rebinding is not fully prevented. Jazz applies target validation to browser requests, but it does not pin destination IPs at connection time.

Do not expose this tool as a public multi-user service. Production deployment requires hardened connection-time destination enforcement, redirect-by-redirect validation, network egress restrictions, authentication, rate limits, audit logging, and independent security review.

Read [SECURITY.md](SECURITY.md) before use.

## Project policies

- [Security Policy](SECURITY.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Contributing Guide](CONTRIBUTING.md)
- [Architecture](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Autobot Responsibilities](docs/autobot-responsibilities.md)

## License

MIT. See [LICENSE](LICENSE).

## Author

**Subir Sutradhar**
