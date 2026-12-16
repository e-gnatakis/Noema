#!/usr/bin/env python3
"""Measure blind, pairwise structural agreement between independent decoders.

Only observable JSON reconstructions are compared. No answer key or private
reasoning is used; agreement is not evidence that a shared interpretation is true.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from tools.noema_language_score import score_reconstruction
    from tools.noema_language_target import validate_target
except ModuleNotFoundError:
    from noema_language_score import score_reconstruction
    from noema_language_target import validate_target

PREDICTION_FIELDS = {
    "trial_id", "model_id", "model_version", "prompt_version",
    "prompt_sha256", "decoding", "timestamp_utc", "raw_output",
}


def _index_predictions(label: str, rows: list[dict[str, Any]]):
    indexed, model_ids, prompt_versions, prompt_hashes = {}, set(), set(), set()
    for number, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != PREDICTION_FIELDS:
            raise ValueError(f"{label} row {number}: prediction fields do not match capture schema")
        trial_id = row["trial_id"]
        if not isinstance(trial_id, str) or not trial_id:
            raise ValueError(f"{label} row {number}: trial_id must be non-empty")
        if trial_id in indexed:
            raise ValueError(f"{label}: duplicate prediction for {trial_id}")
        for field in ("model_id", "model_version", "prompt_version", "timestamp_utc"):
            if not isinstance(row[field], str) or not row[field].strip():
                raise ValueError(f"{label} {trial_id}: {field} must be non-empty")
        digest = row["prompt_sha256"]
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"{label} {trial_id}: invalid prompt_sha256")
        if not isinstance(row["decoding"], dict):
            raise ValueError(f"{label} {trial_id}: decoding must be an object")
        if not isinstance(row["raw_output"], str) or not row["raw_output"].strip():
            raise ValueError(f"{label} {trial_id}: raw_output must be non-empty")
        try:
            output = json.loads(row["raw_output"])
        except json.JSONDecodeError as error:
            raise ValueError(f"{label} {trial_id}: raw_output is not valid JSON") from error
        try:
            validate_target(output)
        except ValueError as error:
            raise ValueError(f"{label} {trial_id}: output violates target schema: {error}") from error
        indexed[trial_id] = output
        model_ids.add(row["model_id"])
        prompt_versions.add(row["prompt_version"])
        prompt_hashes.add(row["prompt_sha256"])
    if len(model_ids) != 1:
        raise ValueError(f"{label}: one capture must contain exactly one model_id")
    if len(prompt_versions) != 1 or len(prompt_hashes) != 1:
        raise ValueError(f"{label}: one capture must use exactly one prompt version and hash")
    return indexed, {
        "model_id": next(iter(model_ids)),
        "prompt_version": next(iter(prompt_versions)),
        "prompt_sha256": next(iter(prompt_hashes)),
    }


def compare_decoders(decoder_predictions: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Compare complete matched trial sets from at least two distinct decoders."""
    if not isinstance(decoder_predictions, dict) or len(decoder_predictions) < 2:
        raise ValueError("at least two decoder captures are required")
    labels = list(decoder_predictions)
    if any(not isinstance(label, str) or not label.strip() for label in labels):
        raise ValueError("decoder labels must be non-empty strings")
    labels.sort()

    indexed, metadata = {}, {}
    for label in labels:
        indexed[label], metadata[label] = _index_predictions(label, decoder_predictions[label])
    model_ids = {label: item["model_id"] for label, item in metadata.items()}
    if len(set(model_ids.values())) != len(model_ids):
        raise ValueError("decoder captures must have distinct model_id values")
    prompt_pairs = {(item["prompt_version"], item["prompt_sha256"]) for item in metadata.values()}
    if len(prompt_pairs) != 1:
        raise ValueError("decoder captures must use the same prompt version and SHA-256")

    reference = set(indexed[labels[0]])
    for label in labels[1:]:
        actual = set(indexed[label])
        if actual != reference:
            raise ValueError(
                f"{label}: trial coverage differs; "
                f"missing={sorted(reference-actual)}, extra={sorted(actual-reference)}"
            )
    if not reference:
        raise ValueError("decoder captures contain no trials")

    pairs, per_trial = [], []
    for i, left in enumerate(labels):
        for right in labels[i + 1:]:
            scores = []
            for trial_id in sorted(reference):
                score = score_reconstruction(indexed[left][trial_id], indexed[right][trial_id])
                scores.append(score)
                per_trial.append({
                    "trial_id": trial_id,
                    "decoder_a": left,
                    "decoder_b": right,
                    "exact_match": score["exact_match"],
                    "field_precision": score["precision"],
                    "field_recall": score["recall"],
                    "field_f1": score["f1"],
                    "field_counts": score["field_counts"],
                    "missing_fields": score["missing_fields"],
                    "extra_fields": score["extra_fields"],
                    "mismatched_fields": score["mismatched_fields"],
                })
            count = len(scores)
            exact = sum(score["exact_match"] for score in scores)
            pairs.append({
                "decoder_a": left,
                "model_a": model_ids[left],
                "decoder_b": right,
                "model_b": model_ids[right],
                "trial_count": count,
                "exact_matches": exact,
                "exact_agreement_rate": round(exact / count, 6),
                "mean_field_precision": round(sum(s["precision"] for s in scores) / count, 6),
                "mean_field_recall": round(sum(s["recall"] for s in scores) / count, 6),
                "mean_field_f1": round(sum(s["f1"] for s in scores) / count, 6),
            })

    prompt_version, prompt_sha256 = next(iter(prompt_pairs))
    return {
        "profile": "NOEMA-CROSS-DECODER-AGREEMENT/0.1",
        "decoder_count": len(labels),
        "trial_count_per_decoder": len(reference),
        "pair_count": len(pairs),
        "prompt_version": prompt_version,
        "prompt_sha256": prompt_sha256,
        "coverage_complete": True,
        "comparison": "Pairwise structural comparison of validated observable JSON outputs; no gold target or private reasoning is used.",
        "interpretation_limit": "Agreement is not proof of correctness or semantic equivalence; shared errors and representation-specific ambiguities may produce agreement.",
        "pairs": pairs,
        "trials": per_trial,
    }


def _read_jsonl(path: Path):
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as error:
            raise ValueError(f"{path} line {line_number}: invalid JSON") from error
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", action="append", required=True, metavar="LABEL=PATH",
                        help="decoder label and JSONL capture; provide at least twice")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    captures = {}
    for spec in args.predictions:
        if "=" not in spec:
            parser.error("--predictions must use LABEL=PATH")
        label, raw_path = spec.split("=", 1)
        if not label or not raw_path or label in captures:
            parser.error("labels and paths must be non-empty; labels unique")
        captures[label] = _read_jsonl(Path(raw_path))
    result = compare_decoders(captures)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        key: result[key]
        for key in ("profile", "decoder_count", "trial_count_per_decoder", "pair_count")
    }, indent=2))


if __name__ == "__main__":
    main()
