# Optimus Prime

**Website Monitoring and Operational Intelligence Platform**

Version: **1.300**

Optimus Prime is a modular Python command-line platform for concurrent website monitoring, browser investigation, evidence-backed diagnostics, incident correlation, engineering benchmark analysis, service metrics, and optional NVIDIA Nemotron Ultra reviews. Optimus coordinates work. Each Autobot owns one responsibility.

## Autobot team

| Autobot | Emoji | Responsibility | Implementation |
|---|---|---|---|
| Optimus Prime | 🚛 | Mission orchestration and result consolidation | Active |
| Ironhide | 🛡️ | URL safety policy and outbound target validation | Active |
| Bumblebee | 🐝 | HTTP transport, availability checks, retries, and concurrency | Active |
| Ratchet | ⚙️ | HTTP failure classification and technical diagnostics | Active |
| Jazz | 🎷 | Browser inspection, frontend evidence, and qualified RCA | Active, optional Playwright dependency |
| Prowl | 🚓 | Cross-target incident correlation and timelines | Active |
| Wheeljack | 🔧 | Recorded benchmark comparison and engineering experiment analysis | Active |
| Perceptor | 🧠 | Service metrics, latency percentiles, and robust anomaly signals | Active |

Optimus coordinates. It does not perform specialist work. Specialists do not call one another directly. Shared capabilities such as storage, Excel generation, terminal rendering, configuration, and the Nemotron API client remain platform services.

See [Autobot Responsibilities](docs/autobot-responsibilities.md) for input and output boundaries.

## Features

- HTTP monitoring with HTTPX connection pooling.
- Bounded concurrent batches, retries, and SQLite evidence persistence.
- Deterministic Ratchet diagnostics and Prowl incident correlation.
- Jazz browser investigation using Playwright, with qualified RCA and evidence references.
- Wheeljack comparison of recorded benchmark candidates using median and p95 latency.
- Perceptor service success/failure rates, error distributions, latency percentiles, and median-absolute-deviation outlier signals.
- Optional NVIDIA Nemotron Ultra evidence review through NVIDIA's OpenAI-compatible chat completions API.
- Coloured terminal output with a distinct emoji for each Autobot.
- Live animated, stage-by-stage progress bars for Ironhide validation, Bumblebee HTTP checks, Ratchet diagnosis, and Jazz browser investigations. Progress advances only when real tasks complete; TTY terminals animate the spinner while work is in flight.
- Styled Excel workbook with summary and failed-websites sheets.

## Download a 1,000-site test set

Optimus includes a small helper that downloads the latest top-domain ranking from [Tranco](https://tranco-list.eu/), validates domain syntax, and creates a plain URL list. Tranco provides a daily updated research-oriented ranking; its popularity ranking is not permission to probe or security-test those sites.

~~~bash
python scripts/download_tranco_targets.py --count 1000 --output targets-tranco-1000.txt
wc -l targets-tranco-1000.txt
~~~

Then run a conservative availability-only mission:

~~~bash
python main.py run targets-tranco-1000.txt --workers 5 --retries 0 --timeout 8 --browser-limit 10
~~~

This contacts third-party websites. Keep concurrency low, do not run vulnerability scans, and stop if operators object or rate-limit the traffic. The generated file is local and is not committed to the repository.

Direct source: [Tranco latest top-1M CSV archive](https://tranco-list.eu/top-1m.csv.zip). The helper requests the current list ID and downloads only the number of domains you choose.

## Requirements

- Python 3.11 or newer.
- Windows, macOS, or Linux.
- Chromium is required only for Jazz browser investigation.
- NVIDIA API credentials are required only for ai-review.

## Install

~~~bash
git clone https://github.com/subircodz/optimus-prime.git
cd optimus-prime
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
~~~

On Windows PowerShell:

~~~powershell
.venv\Scripts\Activate.ps1
~~~

### Enable Jazz browser investigation

~~~bash
python -m pip install -e ".[browser]"
python -m playwright install chromium
~~~

The standard HTTP monitor does not require Playwright. If browser support is missing, Jazz reports the setup requirement instead of pretending an investigation ran.

## Configure NVIDIA Nemotron Ultra

The repository includes `.env.example`, not a real `.env`. The real `.env` is created locally and is intentionally ignored by Git so your API key cannot be committed. Dotfiles may be hidden in your file manager; press Ctrl+H to display them.

Copy the example configuration and add your NVIDIA API key locally.

Linux/macOS:

~~~bash
cp .env.example .env
~~~

Windows PowerShell:

~~~powershell
Copy-Item .env.example .env
~~~

Edit the local .env file:

~~~dotenv
NVIDIA_API_KEY=your_nvidia_api_key
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL=nvidia/nemotron-3-ultra-550b-a55b
~~~

Never commit .env or paste API keys into issues, logs, screenshots, or chat. .env is ignored by Git. The configured model ID is the default; actual model access depends on NVIDIA account permissions and endpoint availability. Optimus does not send data to NVIDIA unless you explicitly run ai-review.

## One-command autonomous mission (recommended)

Put one website URL per line in a UTF-8 text file. Then run:

~~~bash
python main.py run targets.txt
~~~

This is the primary operator workflow. Optimus coordinates and delegates. During execution, the terminal shows live coloured progress for each active Autobot, including completed targets, total targets, and percentage. In redirected logs, it prints periodic progress snapshots instead of carriage-return animation.

1. **Ironhide** validates every target before any connection.
2. **Bumblebee** performs bounded concurrent HTTP checks and retries.
3. **Ratchet** classifies final failures and preserves diagnostic evidence.
4. **Jazz** investigates a bounded sample of failed sites in Chromium when Playwright is installed.
5. **Prowl** correlates failures into candidate incidents.
6. **Perceptor** calculates reliability, error distributions, latency percentiles and outlier signals.
7. **Wheeljack** compares this run's observed response times by host. This is not a controlled benchmark.
8. **Nemotron Ultra** optionally reviews a redacted summary when NVIDIA_API_KEY is configured. Only hostnames and operational metrics are sent, not URL paths, query strings, credentials or request bodies.

Optimus prints one coloured final report and writes:
- `reports/optimus-final-report.json`: consolidated evidence and specialist findings.
- `reports/optimus-final-report.xlsx`: summary and failed websites, including retry and diagnostic reasons.
- `reports/jazz-batch-<mission-id>.json`: browser evidence, when Jazz is available.

Options:

~~~bash
python main.py run targets.txt --workers 10 --retries 1 --timeout 8
python main.py run targets.txt --browser-limit 10
python main.py run targets.txt --no-browser
python main.py run targets.txt --no-ai
python main.py run targets.txt --output reports/my-mission.json
~~~

Defaults are deliberately conservative for third-party targets. Use only websites you own or are authorised to monitor. A public popularity ranking is not permission to perform security testing.

To open the interactive command center:

~~~bash
python main.py
~~~

Inside it, enter `run targets.txt` to start the same complete mission.

| Command | Purpose |
|---|---|
| run <file> | Run the full autonomous mission and consolidated report |\n| help | List every command and examples |
| version | Show version 1.300 |
| team | Show all eight Autobots |
| status | Show platform status |
| monitor <url> | Run one HTTP check |
| monitor-batch <file> | Run a bounded batch and write an Excel report |
| investigate <url> | Run Jazz browser inspection and RCA |
| history [url] | Show saved HTTP observations |
| incidents | Correlate recent failures with Prowl |
| perceptor <observations.json> | Analyze serialized monitoring observations |
| wheeljack <benchmarks.json> | Compare benchmark samples for named candidates |
| ai-review <evidence.json> | Ask Nemotron Ultra for an evidence-grounded review |
| clear | Clear the terminal |
| exit | Shut down the command center |

## Complete command reference\n\nRun `help` inside the interactive console to display all commands and examples. Every command is also available as a direct one-shot invocation, such as `python main.py team` or `python main.py monitor https://example.com`.\n\n## Perceptor metrics

Provide a JSON array of serialized observation objects, such as an export from the evidence store. Perceptor writes a timestamped JSON report under reports/. It calculates success and failure rates, error-kind counts, median and p95 latency, median absolute deviation, and latency outlier candidates.

A statistical outlier is a signal for investigation, not proof of an incident or root cause.

## Wheeljack benchmark comparison

Provide a JSON object mapping candidate names to latency samples in milliseconds:

~~~json
{
  "baseline": [120, 115, 132, 118, 125],
  "candidate-a": [98, 102, 101, 96, 105]
}
~~~

Wheeljack reports sample count, median, p95, minimum, maximum, and the candidate with the lowest median latency. It analyzes supplied samples; it does not execute arbitrary benchmark code or claim that test environments were equivalent.

## Nemotron Ultra review

~~~text
ai-review reports/perceptor-20261227T000000Z.json
~~~

Nemotron receives only the JSON file you explicitly provide. Its output separates observations from hypotheses and is advisory. Verify claims against source evidence. It cannot access your monitoring environment, logs, or infrastructure unless those data are included in the file.

## Batch monitoring and Excel output

Create a UTF-8 text file with one URL per line. Blank lines and lines beginning with # are ignored. Duplicate normalized targets are removed.

~~~text
monitor-batch targets.txt --workers 50 --retries 2 --timeout 10
~~~

The default report is optimus-batch-<batch-id>.xlsx in the current directory. Choose a report path with --output reports/results.xlsx.

The workbook contains a summary sheet and a failed-websites sheet with target, HTTP status, final error, Ratchet reason, attempt count, retry history, duration, final URL, and optional Jazz RCA fields.

Enable Jazz for a bounded number of failed targets:

~~~text
monitor-batch targets.txt --workers 50 --retries 2 --timeout 10 --browser --browser-limit 20 --browser-workers 2 --output reports/results.xlsx
~~~

## Retry policy

| Failure | Behaviour |
|---|---|
| Connect errors, timeouts, DNS lookup failures | Bounded retry |
| Remote protocol and transient network errors | Bounded retry |
| HTTP 408, 425, 429, 500, 502, 503, 504 | Bounded retry |
| HTTP 404 and ordinary 4xx responses | No retry |
| Invalid URL or blocked destination | No request |
| TLS validation failure | No retry |

Retries use bounded exponential backoff with jitter. Final results preserve the final error and earlier retry categories.

## Data and reports

SQLite evidence is stored under ~/.optimus-prime/evidence.sqlite3 by default. Set OPTIMUS_DATA_DIR to select another directory. Generated reports may contain website URLs and operational metadata. Treat them as sensitive operational data and do not commit real monitoring output to this public repository.

## Development

~~~bash
python -m pytest
ruff check .
~~~

Install browser support for manual Jazz checks:

~~~bash
python -m pip install -e ".[browser]"
python -m playwright install chromium
~~~

## Security status

This is a local CLI, not a hardened public multi-user URL-fetching service. Ironhide validates destinations before requests, but the HTTP client and browser resolve hostnames again at connection time. DNS rebinding is not fully prevented. Jazz validates browser requests but does not pin destination IPs at connection time.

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
