# 🤖 Optimus Prime

> **Website Monitoring & Operational Intelligence Platform**

Optimus Prime is a modular Python project for website monitoring and evidence-based operational investigation. Optimus coordinates missions; specialist Autobots own separate responsibilities.

## The Autobot team

| Transformer | Responsibility |
|---|---|
| **Optimus Prime** | Mission planning, specialist assignment, result consolidation |
| **Bumblebee** | HTTP availability and website monitoring |
| **Jazz** | Browser rendering, navigation, and interaction checks |
| **Ratchet** | Deterministic HTTP failure classification and evidence-linked diagnostics |
| **Ironhide** | Security checks and network-safety policy |
| **Prowl** | Incident correlation, timelines, and evidence-linked hypotheses |
| **Wheeljack** | Engineering experiments and isolated integrations |

The Report Engine, Evidence Store, configuration, and notification service are shared platform components, not Transformers. See [Autobot Responsibilities](docs/autobot-responsibilities.md).

## What works now

The first working mission path is implemented: Optimus Prime routes a mission through a specialist registry to Bumblebee, who performs the HTTP check. Bumblebee's monitoring capability includes:

- Validates HTTP(S) target URLs and rejects localhost, private/reserved IPs, credentialed URLs, and hostnames that resolve to non-public addresses.
- Makes one real HTTP GET request with a 10-second timeout.
- Does not automatically follow redirects.
- Records status code, measured duration, final URL, redirect location, and a structured error category.
- Treats HTTP 4xx/5xx responses as failed checks.
- Streams responses without downloading/storing response bodies.
- Runs Ratchet's deterministic diagnosis rules and stores evidence-linked diagnostics.
- Ignores ambient HTTP proxy environment variables.
- Does not store exception text.
- Saves observations and Ratchet diagnostics in a local SQLite evidence database.
- Provides `history [url]` to inspect saved checks and Ratchet diagnoses.
- Provides `incidents` to ask Prowl to group recent failures into candidate incidents.
- Includes unit tests for missions, specialist delegation, observations, HTTP transport, storage, and target validation.

Run a check from the command center:

```bash
python main.py
```

Then enter:

```text
monitor https://Example.com/Status
history
history https://Example.com/Status
incidents
```

Observations are stored in `~/.optimus-prime/evidence.sqlite3` by default. Set `OPTIMUS_DATA_DIR` to use another data directory.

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
4. **Jazz:** browser-based checks through a separate browser adapter.
5. **Prowl:** candidate incident correlation and evidence timelines.
6. **Ironhide:** stronger security policy and security-oriented checks.
7. **Wheeljack:** integrations and engineering experiments.
8. **Optimus Prime:** mission orchestration and consolidated reports.

Incident intelligence will only be implemented after reliable observations can be collected and persisted. Correlation will never be presented as proof of root cause.

## Project status

The project is in active foundation development. Optimus Prime delegates HTTP monitoring to Bumblebee, technical classification to Ratchet, and time-window incident analysis to Prowl. Observations and linked diagnoses are stored locally; `history` displays them and `incidents` groups recent failures into candidate incidents. Browser automation, deeper Ratchet diagnostics, full incident lifecycle and resolution tracking, production-grade SSRF protection, and notifications are still planned.

## Documentation

- [Architecture](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Autobot Responsibilities](docs/autobot-responsibilities.md)
- [Incident Intelligence Design](docs/incident-intelligence.md)
- [Contributing](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)

## License

MIT. See [LICENSE](LICENSE).

## Author

**Subir Sutradhar**
