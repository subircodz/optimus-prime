"""Run Perceptor metrics over a JSON observation export."""

import json
from datetime import datetime, timezone
from pathlib import Path

from src.autobots.perceptor import Perceptor
from src.models.observation import Observation


def execute(arguments: list[str]) -> bool:
    if len(arguments) != 1:
        print("Usage: perceptor <observations.json>")
        return True
    try:
        payload = json.loads(Path(arguments[0]).expanduser().read_text(encoding="utf-8"))
        raw = payload.get("observations") if isinstance(payload, dict) else payload
        if not isinstance(raw, list) or not all(isinstance(item, dict) for item in raw):
            raise ValueError("Input must be a JSON list of serialized observations.")
        result = Perceptor().analyze([Observation.from_dict(item) for item in raw])
        output = Path("reports")
        output.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        report = output / f"perceptor-{stamp}.json"
        report.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result, indent=2))
        print(f"Perceptor report saved: {report}")
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(f"Perceptor could not analyze the input: {exc}")
    return True
