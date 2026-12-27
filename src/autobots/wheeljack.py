"""Wheeljack: reproducible comparison of engineering benchmark runs."""

from datetime import datetime, timezone
from math import ceil, isfinite
from statistics import median
from typing import Mapping, Sequence

from src.autobots.base import Autobot
from src.core.mission import Mission


class Wheeljack(Autobot):
    """Compare recorded benchmark samples without executing arbitrary code."""

    name = "Wheeljack"
    MAX_CANDIDATES = 20
    MAX_SAMPLES_PER_CANDIDATE = 100_000

    def compare_benchmarks(
        self, samples: Mapping[str, Sequence[float]]
    ) -> dict[str, object]:
        """Summarize candidate latency samples in milliseconds.

        Lower median latency wins. This is descriptive, not proof that candidates
        were measured under identical environmental conditions.
        """
        if not samples:
            raise ValueError("At least one benchmark candidate is required")
        if len(samples) > self.MAX_CANDIDATES:
            raise ValueError("Too many benchmark candidates")

        candidates: list[dict[str, object]] = []
        for name, raw_values in samples.items():
            label = str(name).strip()
            if not label or len(label) > 80:
                raise ValueError("Candidate names must contain 1 to 80 characters")
            if not raw_values:
                raise ValueError(f"Candidate {label!r} has no samples")
            if len(raw_values) > self.MAX_SAMPLES_PER_CANDIDATE:
                raise ValueError(f"Candidate {label!r} has too many samples")

            values = [float(value) for value in raw_values]
            if any(not isfinite(value) or value < 0 for value in values):
                raise ValueError("Benchmark samples must be finite and non-negative")
            ordered = sorted(values)
            p95_index = max(0, ceil(0.95 * len(ordered)) - 1)
            candidates.append({
                "name": label,
                "sample_count": len(ordered),
                "median_ms": round(median(ordered), 3),
                "p95_ms": round(ordered[p95_index], 3),
                "min_ms": round(ordered[0], 3),
                "max_ms": round(ordered[-1], 3),
            })

        candidates.sort(
            key=lambda item: (item["median_ms"], item["p95_ms"], item["name"])
        )
        return {
            "method": "recorded-sample-median-then-p95",
            "winner_by_latency": candidates[0]["name"],
            "candidates": candidates,
            "limitations": [
                "Only supplied samples were analyzed.",
                "No benchmark workload was executed by Wheeljack.",
                "Differences in host load and test conditions may invalidate comparisons.",
            ],
        }

    def execute(self, mission: Mission) -> Mission:
        """Analyze a benchmark sample mapping attached to the mission."""
        raw = mission.result.get("samples")
        if not isinstance(raw, Mapping):
            raise ValueError("Wheeljack requires a samples mapping")
        mission.result = self.compare_benchmarks(raw)
        mission.status = "Completed"
        mission.completed_at = datetime.now(timezone.utc)
        return mission
