# Versioning

The project version is defined in two places that must remain synchronized:

- `pyproject.toml` controls package metadata.
- `src/version.py` controls the command center banner and the `version` command.

Current version: **1.300**

Version values are intentionally displayed as three numeric components in the requested format. Keep the literal string `1.300` in user-facing output. Do not shorten it to `1.3` or `1.30`.

Before publishing a release:

1. Confirm both version declarations match.
2. Run the complete test suite and Ruff.
3. Build and inspect the source distribution and wheel.
4. Review the security limitations and dependency list.
5. Create a Git tag only after the release candidate is approved.

The current repository branch is a release candidate. A version declaration alone does not mean a GitHub Release has been published.
