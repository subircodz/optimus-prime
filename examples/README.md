# Monitoring test targets

The `targets.txt` file contains a mix of public baseline targets, HTTP status test endpoints, timeout behavior, malformed URLs, unsupported schemes, and private or reserved destinations.

Run it from the Optimus command center:

```text
monitor-batch examples/targets.txt --workers 10 --retries 2 --timeout 5 --output reports/optimus-test-results.xlsx
```

Expected behaviour:

- Public baseline endpoints should normally respond.
- HTTP status endpoints should exercise selected retry and final status handling.
- The delay endpoint may time out with a 5 second request timeout.
- The reserved `.invalid` hostname should fail DNS resolution.
- Malformed URLs, credentials, unsupported schemes, localhost, loopback, and reserved IP targets should be rejected by Ironhide before an HTTP request.
- Bumblebee does not follow redirects. A redirect response is recorded instead of visiting its destination.

HTTPBin is a third-party public test service. Its availability and response behavior can change. Do not treat these endpoints as a permanent CI dependency.

Only test websites you own or have permission to monitor. The private and malformed examples are included to verify local rejection behavior, not to probe private networks.
