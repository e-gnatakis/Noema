"""Score a Run 002 reconstruction against a versioned target candidate.

Only observable structured output is compared. This does not establish
semantic equivalence and never requests private chain-of-thought.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from run002_semantic_target import validate_run002_target

UNORDERED_ARRAY_KEYS = {"truth_alternatives"}


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def _flatten(value: Any, path: str = "$",
             parent_key: str | None = None) -> dict[str, Any]:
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


def score_run002_reconstruction(gold: Any, prediction: Any) -> dict[str, Any]:
    """Validate both targets, then return exact and field-level structural scores."""
    validate_run002_target(gold)
    validate_run002_target(prediction)
    gold_fields = _flatten(gold)
    predicted_fields = _flatten(prediction)
    gold_paths, predicted_paths = set(gold_fields), set(predicted_fields)
    common = gold_paths & predicted_paths
    mismatched = sorted(path for path in common
                        if gold_fields[path] != predicted_fields[path])
    correct = sorted(path for path in common
                     if gold_fields[path] == predicted_fields[path])
    missing = sorted(gold_paths - predicted_paths)
    extra = sorted(predicted_paths - gold_paths)

    gold_count, predicted_count = len(gold_fields), len(predicted_fields)
    precision = len(correct) / predicted_count if predicted_count else (1.0 if not gold_count else 0.0)
    recall = len(correct) / gold_count if gold_count else (1.0 if not predicted_count else 0.0)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    return {
        "profile": "NOEMA-RUN-002-STRUCTURAL-SCORE/0.1",
        "exact_match": not missing and not extra and not mismatched,
        "field_counts": {
            "gold": gold_count, "predicted": predicted_count,
            "correct": len(correct), "missing": len(missing),
            "extra": len(extra), "mismatched": len(mismatched),
        },
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "f1": round(f1, 6),
        "missing_fields": missing,
        "extra_fields": extra,
        "mismatched_fields": [
            {"path": path, "gold": gold_fields[path],
             "predicted": predicted_fields[path]}
            for path in mismatched
        ],
        "scoring_note": (
            "truth_alternatives is order-insensitive; record order and all other "
            "arrays preserve order. Structural scoring is not proof of semantic equivalence."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", required=True, type=Path)
    parser.add_argument("--prediction", required=True, type=Path)
    args = parser.parse_args()
    gold = json.loads(args.gold.read_text(encoding="utf-8"))
    prediction = json.loads(args.prediction.read_text(encoding="utf-8"))
    result = score_run002_reconstruction(gold, prediction)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
