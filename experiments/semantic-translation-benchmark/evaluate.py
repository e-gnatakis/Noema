"""Score structured semantic reconstructions against pilot benchmark labels."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DATASET = HERE / "cases.json"
CATEGORICAL_FIELDS = (
    "speech_act", "proposition", "polarity", "modality", "condition",
    "scope", "attribution", "reference", "epistemic_status", "quantifier",
)
SET_FIELDS = ("constraints", "unsupported_claims")
ALL_FIELDS = CATEGORICAL_FIELDS + SET_FIELDS


def load_dataset(path: Path = DATASET) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    validate_dataset(data)
    return data


def validate_dataset(data: dict[str, Any]) -> None:
    if not isinstance(data, dict) or not isinstance(data.get("cases"), list):
        raise ValueError("dataset must contain a cases array")
    ids: set[str] = set()
    for case in data["cases"]:
        if not isinstance(case, dict) or not isinstance(case.get("id"), str):
            raise ValueError("every case must have a string id")
        if case["id"] in ids:
            raise ValueError(f"duplicate case id: {case['id']}")
        ids.add(case["id"])
        gold = case.get("gold")
        if not isinstance(gold, dict):
            raise ValueError(f"{case['id']}: gold must be an object")
        missing = set(ALL_FIELDS) - set(gold)
        extra = set(gold) - set(ALL_FIELDS)
        if missing or extra:
            raise ValueError(
                f"{case['id']}: gold fields mismatch; missing={sorted(missing)}, "
                f"extra={sorted(extra)}"
            )
        for field in CATEGORICAL_FIELDS:
            if gold[field] is not None and not isinstance(gold[field], str):
                raise ValueError(f"{case['id']}: {field} must be a string or null")
        for field in SET_FIELDS:
            if (not isinstance(gold[field], list)
                    or not all(isinstance(item, str) for item in gold[field])):
                raise ValueError(f"{case['id']}: {field} must be a string array")


def _set_scores(expected: list[str], predicted: list[str]) -> dict[str, float]:
    gold, guess = set(expected), set(predicted)
    if not gold and not guess:
        return {"precision": 1.0, "recall": 1.0, "f1": 1.0}
    overlap = len(gold & guess)
    precision = overlap / len(guess) if guess else 0.0
    recall = overlap / len(gold) if gold else 0.0
    f1 = (2 * precision * recall / (precision + recall)
          if precision + recall else 0.0)
    return {"precision": precision, "recall": recall, "f1": f1}


def score_case(gold: dict[str, Any], prediction: dict[str, Any]) -> dict[str, Any]:
    fields: dict[str, Any] = {}
    exact = 0
    for field in CATEGORICAL_FIELDS:
        correct = field in prediction and prediction[field] == gold[field]
        exact += int(correct)
        fields[field] = {"exact": correct}
    for field in SET_FIELDS:
        value = prediction.get(field) if field in prediction else ["<missing-field>"]
        if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
            value = ["<invalid-prediction-type>"]
        scores = _set_scores(gold[field], value)
        exact_match = set(gold[field]) == set(value)
        exact += int(exact_match)
        fields[field] = {"exact": exact_match, **scores}
    return {
        "exact_fields": exact,
        "total_fields": len(ALL_FIELDS),
        "exact_match": exact == len(ALL_FIELDS),
        "fields": fields,
    }


def evaluate(dataset: dict[str, Any], predictions: dict[str, Any]) -> dict[str, Any]:
    validate_dataset(dataset)
    if not isinstance(predictions, dict):
        raise ValueError("predictions must be an object keyed by case id")
    known_ids = {case["id"] for case in dataset["cases"]}
    unknown = set(predictions) - known_ids
    if unknown:
        raise ValueError(f"predictions contain unknown case ids: {sorted(unknown)}")

    results: dict[str, Any] = {}
    field_correct = {field: 0 for field in ALL_FIELDS}
    for case in dataset["cases"]:
        prediction = predictions.get(case["id"], {})
        if not isinstance(prediction, dict):
            prediction = {}
        result = score_case(case["gold"], prediction)
        results[case["id"]] = result
        for field in ALL_FIELDS:
            if result["fields"][field]["exact"]:
                field_correct[field] += 1

    total_cases = len(dataset["cases"])
    total_fields = total_cases * len(ALL_FIELDS)
    exact_total = sum(field_correct.values())
    return {
        "benchmark_version": dataset.get("benchmark_version"),
        "case_count": total_cases,
        "field_count": len(ALL_FIELDS),
        "overall_field_accuracy": exact_total / total_fields if total_fields else 0.0,
        "case_exact_match_rate": (
            sum(item["exact_match"] for item in results.values()) / total_cases
            if total_cases else 0.0
        ),
        "per_field_exact_accuracy": {
            field: field_correct[field] / total_cases if total_cases else 0.0
            for field in ALL_FIELDS
        },
        "cases": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    dataset = load_dataset()
    predictions = {}
    if args.predictions:
        predictions = json.loads(args.predictions.read_text(encoding="utf-8"))
    print(json.dumps(evaluate(dataset, predictions), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
