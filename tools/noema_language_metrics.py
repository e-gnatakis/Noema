#!/usr/bin/env python3
"""Measure reproducible UTF-8 sizes for paired NOEMA language baselines.

Token counts and latency are intentionally not estimated here: those require a
named tokenizer/runtime and a measured execution environment.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

try:
    from tools.noema_language_target import validate_target
except ModuleNotFoundError:  # direct script execution from the tools directory
    from noema_language_target import validate_target


def measure_baselines(pilot: dict[str, Any], baselines: dict[str, Any]) -> list[dict[str, Any]]:
    pilot_cases = {case["id"]: case for case in pilot.get("cases", [])}
    baseline_cases = baselines.get("cases", [])
    if len(pilot_cases) != len(pilot.get("cases", [])):
        raise ValueError("pilot contains duplicate case IDs")
    seen: set[str] = set()
    rows = []
    for case in baseline_cases:
        case_id = case.get("id")
        if not isinstance(case_id, str) or case_id in seen:
            raise ValueError("baseline case IDs must be unique strings")
        seen.add(case_id)
        if case_id not in pilot_cases:
            raise ValueError(f"baseline case {case_id!r} has no matching NOEMA fixture")
        if case.get("noema_case_id") != case_id:
            raise ValueError(f"baseline case {case_id!r} points to a different NOEMA fixture")
        validate_target(case.get("gold"))
        if case.get("json_baseline") == case.get("gold"):
            raise ValueError(f"JSON baseline for {case_id!r} must be structurally distinct from the semantic target")
        noema = pilot_cases[case_id]["frame"]
        english = case.get("english")
        if not isinstance(english, str) or not english:
            raise ValueError(f"baseline case {case_id!r} has no controlled-English encoding")
        json_text = json.dumps(
            case["json_baseline"], ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        rows.append({
            "case_id": case_id,
            "utf8_bytes": {
                "controlled_english": len(english.encode("utf-8")),
                "json_compact_canonical": len(json_text.encode("utf-8")),
                "noema_sx_0_2": len(noema.encode("utf-8")),
            },
        })
    if seen != set(pilot_cases):
        missing = sorted(set(pilot_cases) - seen)
        raise ValueError(f"baseline corpus missing pilot cases: {missing}")
    return rows


def main() -> None:
    root = Path(__file__).parents[1]
    pilot = json.loads((root / "experiments/language/noema-language-pilot-0.1.json").read_text())
    baselines = json.loads((root / "experiments/language/noema-language-baselines-0.1.json").read_text())
    result = {
        "profile": "NOEMA-LANGUAGE-BYTE-METRICS/0.1",
        "unit": "UTF-8 bytes",
        "token_counts": "not measured; tokenizer and version required",
        "latency": "not measured; runtime and environment required",
        "cases": measure_baselines(pilot, baselines),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
