# Security Policy

## Supported use

Optimus Prime is an early-stage local CLI project. It is not a hardened public URL-fetching service. Do not expose it as a multi-user service or use it to scan targets without authorization.

## Reporting a vulnerability

Please do not publish exploit details, credentials, private URLs, or personal data in a public issue.

Use GitHub's private vulnerability reporting for this repository when it is enabled. If private reporting is unavailable, contact the repository maintainer privately through their GitHub profile. Include the affected version, impact, reproduction steps, and any safe proof of concept.

The maintainers will acknowledge reports as soon as reasonably possible. Please allow time for investigation and a fix before public disclosure.

## Current security limitations

The current target validation is defence in depth, not a complete SSRF boundary.

- Ironhide validates URL schemes, credentials, hostnames, and resolved public IP addresses before HTTP monitoring.
- The HTTP client performs its own DNS resolution when connecting. A DNS rebinding race is therefore not fully prevented.
- Redirect following is disabled in Bumblebee.
- Jazz checks browser requests against the same URL policy, but the browser resolves destinations separately. This does not provide connection-time IP pinning.
- Browser automation can load many subresources. Use low browser concurrency and inspect only targets you are authorized to test.
- The local SQLite database and generated reports may contain target names and diagnostic metadata. Protect them as operational data.

Do not rely on this project as a security control for production infrastructure. Production use requires hardened connection-time destination enforcement, redirect-by-redirect validation, network egress restrictions, authentication, rate limits, audit logging, and independent security review.

## Safe testing

Use the supplied examples and intentionally vulnerable training environments that you own or have permission to test. The public HTTPBin endpoints in `examples/targets.txt` are used for controlled HTTP status and timeout behavior. Private and malformed targets in that file are expected to be rejected locally by Ironhide.
