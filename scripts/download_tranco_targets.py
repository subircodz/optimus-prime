"""Download a small HTTPS target set from the current Tranco ranking."""

import argparse
import csv
import re
from pathlib import Path

import httpx


DOMAIN_PATTERN = re.compile(
    r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$"
)


def download_targets(count: int, output: Path) -> int:
    """Fetch the latest Tranco ranking and write HTTPS URLs."""
    if not 1 <= count <= 10_000:
        raise ValueError("count must be between 1 and 10,000")

    timeout = httpx.Timeout(30.0, connect=10.0)
    headers = {"User-Agent": "OptimusPrime-Monitor/1.300 (local operator tool)"}
    with httpx.Client(timeout=timeout, follow_redirects=True, headers=headers) as client:
        id_response = client.get("https://tranco-list.eu/top-1m-id")
        id_response.raise_for_status()
        list_id = id_response.text.strip()
        if not re.fullmatch(r"[A-Za-z0-9]+", list_id):
            raise ValueError("Tranco returned an unexpected list identifier")

        response = client.get(f"https://tranco-list.eu/download/{list_id}/{count}")
        response.raise_for_status()

    targets: list[str] = []
    for row in csv.reader(response.text.splitlines()):
        if len(row) < 2:
            continue
        domain = row[1].strip().lower().rstrip(".")
        if DOMAIN_PATTERN.fullmatch(domain):
            targets.append(f"https://{domain}")
        if len(targets) == count:
            break

    if not targets:
        raise ValueError("No valid domains were found in the Tranco response")

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(targets) + "\n", encoding="utf-8")
    return len(targets)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create an HTTPS target file from the latest Tranco ranking."
    )
    parser.add_argument("--count", type=int, default=1000, help="number of domains (1-10000)")
    parser.add_argument("--output", type=Path, default=Path("targets-tranco-1000.txt"))
    options = parser.parse_args()
    try:
        count = download_targets(options.count, options.output)
    except (httpx.HTTPError, OSError, ValueError) as exc:
        parser.exit(1, f"Could not download Tranco targets: {type(exc).__name__}: {exc}\n")
    print(f"Created {count:,} HTTPS targets: {options.output}")
    print("Use only for low-rate availability monitoring, not security testing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
