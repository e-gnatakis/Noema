#!/usr/bin/env python3
"""Score a structured reconstruction against a gold semantic record.

The scorer compares observable structured output only. It does not inspect or
request private chain-of-thought and does not infer semantic equivalence beyond
the explicitly order-insensitive alternative collections listed below.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

UNORDERED_ARRAY_KEYS = {"status_alternatives", "role_map_alternatives"}


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _flatten(value: Any, path: str = "$", parent_key: str | None = None) -> dict[str, Any]:
    if isinstance(value, dict):
        if not value:
            return {path: "{}"}
        result: dict[str, Any] = {}
        for key in sorted(value):
            if not isinstance(key, str):
                raise ValueError("reconstruction objects must have string keys")
            result.update(_flatten(value[key], f"{path}.{key}", key))
        return result
    if isinstance(value, list):
        if parent_key in UNORDERED_ARRAY_KEYS:
            return {f"{path}[]": tuple(sorted(_canonical(item) for item in value))}
        if not value:
            return {path: "[]"}
        result: dict[str, Any] = {}
        for index, item in enumerate(value):
            result.update(_flatten(item, f"{path}[{index}]"))
        return result
    return {path: _canonical(value)}


def score_reconstruction(gold: Any, prediction: Any) -> dict[str, Any]:
    """Return exact-match, field-level precision/recall, and explicit errors."""
    gold_fields = _flatten(gold)
    predicted_fields = _flatten(prediction)
    gold_paths, predicted_paths = set(gold_fields), set(predicted_fields)
    common = gold_paths & predicted_paths
    mismatched = sorted(path for path in common if gold_fields[path] != predicted_fields[path])
    correct = sorted(path for path in common if gold_fields[path] == predicted_fields[path])
    missing = sorted(gold_paths - predicted_paths)
    extra = sorted(predicted_paths - gold_paths)

    gold_count = len(gold_fields)
    predicted_count = len(predicted_fields)
    precision = len(correct) / predicted_count if predicted_count else (1.0 if not gold_count else 0.0)
    recall = len(correct) / gold_count if gold_count else (1.0 if not predicted_count else 0.0)
    f1 = (2 * precision * recall / (precision + recall)) if precision + recall else 0.0

    return {
        "exact_match": not missing and not extra and not mismatched,
        "field_counts": {
            "gold": gold_count,
            "predicted": predicted_count,
            "correct": len(correct),
            "missing": len(missing),
            "extra": len(extra),
            "mismatched": len(mismatched),
        },
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "f1": round(f1, 6),
        "missing_fields": missing,
        "extra_fields": extra,
        "mismatched_fields": [
            {"path": path, "gold": gold_fields[path], "predicted": predicted_fields[path]}
            for path in mismatched
        ],
        "scoring_note": "Explicit alternative arrays are order-insensitive; other arrays preserve order. This is structural scoring, not a proof of semantic equivalence.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", required=True, type=Path, help="JSON file containing the gold semantic record")
    parser.add_argument("--prediction", required=True, type=Path, help="JSON file containing the decoder's structured reconstruction")
    args = parser.parse_args()
    gold = json.loads(args.gold.read_text())
    prediction = json.loads(args.prediction.read_text())
    print(json.dumps(score_reconstruction(gold, prediction), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
