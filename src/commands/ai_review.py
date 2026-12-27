"""Run an optional Nemotron Ultra review over a local JSON evidence file."""

import json
from pathlib import Path

from src.engines.intelligence.nemotron import NemotronClient, NemotronError
from src.ui.theme import Theme


def execute(arguments: list[str]) -> bool:
    if len(arguments) != 1:
        print("Usage: ai-review <evidence.json>")
        return True

    path = Path(arguments[0]).expanduser()
    try:
        evidence = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(evidence, dict):
            raise ValueError("The evidence file must contain a JSON object.")
        review = NemotronClient().review(evidence)
    except (OSError, json.JSONDecodeError, ValueError, NemotronError) as exc:
        print(f"{Theme.ERROR}Nemotron review unavailable: {exc}{Theme.RESET}")
        return True

    print()
    print(f"{Theme.BRIGHT}{Theme.TITLE}NEMOTRON ULTRA REVIEW{Theme.RESET}")
    print(review)
    print()
    print(f"{Theme.MUTED}AI output is advisory. Verify every claim against the source evidence.{Theme.RESET}")
    return True
