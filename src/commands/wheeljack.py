"""Run Wheeljack's recorded benchmark comparison from JSON samples."""

import json
from datetime import datetime, timezone
from pathlib import Path

from src.autobots.wheeljack import Wheeljack


def execute(arguments: list[str]) -> bool:
    if len(arguments) != 1:
        print("Usage: wheeljack <benchmarks.json>")
        return True
    try:
        samples = json.loads(
            Path(arguments[0]).expanduser().read_text(encoding="utf-8")
        )
        if not isinstance(samples, dict):
            raise ValueError("Input must be a JSON object mapping candidate names to samples.")
        result = Wheeljack().compare_benchmarks(samples)
        output = Path("reports")
        output.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        report = output / f"wheeljack-{stamp}.json"
        report.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result, indent=2))
        print(f"Wheeljack report saved: {report}")
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(f"Wheeljack could not compare the samples: {exc}")
    return True
