#!/usr/bin/env python3
"""Evaluate completed blind NOEMA language trials against a separate answer key.

Prediction JSONL rows contain observable structured output only. This evaluator
never requests or scores private chain-of-thought.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    from tools.noema_language_score import score_reconstruction
    from tools.noema_language_target import validate_target
except ModuleNotFoundError:  # direct script execution from the tools directory
    from noema_language_score import score_reconstruction
    from noema_language_target import validate_target

PREDICTION_FIELDS = {
    "trial_id", "model_id", "model_version", "prompt_version",
    "prompt_sha256", "decoding", "timestamp_utc", "raw_output",
}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError(f"predictions line {line_number}: invalid JSON: {error}") from error
        if not isinstance(row, dict):
            raise ValueError(f"predictions line {line_number}: each row must be an object")
        rows.append(row)
    return rows


def evaluate(answer_key: dict[str, Any], predictions: list[dict[str, Any]]) -> dict[str, Any]:
    """Require one valid prediction per answer-key trial and aggregate scores."""
    if not isinstance(answer_key, dict) or not isinstance(answer_key.get("trials"), list):
        raise ValueError("answer key must contain a trials array")
    key_rows = answer_key["trials"]
    key_by_id: dict[str, dict[str, Any]] = {}
    for row in key_rows:
        if not isinstance(row, dict) or not isinstance(row.get("trial_id"), str):
            raise ValueError("answer key contains a malformed trial")
        trial_id = row["trial_id"]
        if trial_id in key_by_id:
            raise ValueError(f"answer key contains duplicate trial ID: {trial_id}")
        validate_target(row.get("gold"))
        if row.get("representation") not in {
            "controlled_english", "json_compact_canonical", "noema_sx_0_2"
        }:
            raise ValueError(f"{trial_id}: unsupported representation")
        key_by_id[trial_id] = row

    prediction_by_id: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(predictions, 1):
        if set(row) != PREDICTION_FIELDS:
            missing = sorted(PREDICTION_FIELDS - set(row))
            extra = sorted(set(row) - PREDICTION_FIELDS)
            raise ValueError(f"prediction row {index}: fields mismatch; missing={missing}, extra={extra}")
        trial_id = row["trial_id"]
        if not isinstance(trial_id, str) or trial_id not in key_by_id:
            raise ValueError(f"prediction row {index}: unknown trial ID {trial_id!r}")
        if trial_id in prediction_by_id:
            raise ValueError(f"duplicate prediction for trial ID: {trial_id}")
        for field in ("model_id", "model_version", "prompt_version", "timestamp_utc"):
            if not isinstance(row[field], str) or not row[field].strip():
                raise ValueError(f"{trial_id}: {field} must be a non-empty string")
        if not isinstance(row["prompt_sha256"], str) or not SHA256_RE.fullmatch(row["prompt_sha256"]):
            raise ValueError(f"{trial_id}: prompt_sha256 must be 64 lowercase hexadecimal characters")
        if not isinstance(row["decoding"], dict):
            raise ValueError(f"{trial_id}: decoding must be an object")
        if not isinstance(row["raw_output"], str) or not row["raw_output"].strip():
            raise ValueError(f"{trial_id}: raw_output must be the non-empty raw decoder response")
        try:
            timestamp = datetime.fromisoformat(row["timestamp_utc"].replace("Z", "+00:00"))
            if timestamp.tzinfo is None or timestamp.utcoffset().total_seconds() != 0:
                raise ValueError("timestamp must include an explicit UTC offset")
        except ValueError as error:
            raise ValueError(f"{trial_id}: timestamp_utc must be ISO 8601 UTC") from error
        try:
            output = json.loads(row["raw_output"])
        except json.JSONDecodeError as error:
            raise ValueError(f"{trial_id}: raw_output is not valid JSON: {error}") from error
        if not isinstance(output, dict):
            raise ValueError(f"{trial_id}: decoded output must be a JSON object")
        try:
            validate_target(output)
        except ValueError as error:
            raise ValueError(f"{trial_id}: decoded output violates the semantic target schema: {error}") from error
        prediction_by_id[trial_id] = {**row, "_decoded_output": output}

    missing_ids = sorted(set(key_by_id) - set(prediction_by_id))
    if missing_ids:
        raise ValueError(f"missing predictions for {len(missing_ids)} trial(s): {', '.join(missing_ids)}")

    groups: dict[tuple[str, str, str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    scored_rows = []
    for trial_id in sorted(key_by_id):
        key_row = key_by_id[trial_id]
        prediction = prediction_by_id[trial_id]
        score = score_reconstruction(key_row["gold"], prediction["_decoded_output"])
        decoding_key = json.dumps(
            prediction["decoding"], ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        )
        group_key = (
            prediction["model_id"], prediction["model_version"],
            prediction["prompt_version"], prediction["prompt_sha256"],
            decoding_key, key_row["representation"],
        )
        groups[group_key].append(score)
        scored_rows.append({
            "trial_id": trial_id,
            "case_id": key_row.get("case_id"),
            "repetition": key_row.get("repetition"),
            "representation": key_row["representation"],
            "model_id": prediction["model_id"],
            "model_version": prediction["model_version"],
            "prompt_version": prediction["prompt_version"],
            "prompt_sha256": prediction["prompt_sha256"],
            "decoding": prediction["decoding"],
            "timestamp_utc": prediction["timestamp_utc"],
            "raw_output": prediction["raw_output"],
            "score": score,
        })

    summaries = []
    for group_key in sorted(groups):
        model_id, model_version, prompt_version, prompt_sha, decoding_key, representation = group_key
        scores = groups[group_key]
        count = len(scores)
        summaries.append({
            "model_id": model_id,
            "model_version": model_version,
            "prompt_version": prompt_version,
            "prompt_sha256": prompt_sha,
            "decoding": json.loads(decoding_key),
            "representation": representation,
            "trial_count": count,
            "exact_matches": sum(score["exact_match"] for score in scores),
            "exact_match_rate": round(sum(score["exact_match"] for score in scores) / count, 6),
            "mean_precision": round(sum(score["precision"] for score in scores) / count, 6),
            "mean_recall": round(sum(score["recall"] for score in scores) / count, 6),
            "mean_f1": round(sum(score["f1"] for score in scores) / count, 6),
        })

    metadata = answer_key.get("metadata", {})
    return {
        "profile": "NOEMA-BLIND-TRIAL-RESULTS/0.1",
        "answer_key_trial_count": len(key_by_id),
        "prediction_count": len(prediction_by_id),
        "coverage_complete": True,
        "scoring": "Structural target comparison; no private reasoning is requested or evaluated.",
        "seed": metadata.get("seed") if isinstance(metadata, dict) else None,
        "summaries": summaries,
        "trials": scored_rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answer-key", required=True, type=Path)
    parser.add_argument("--predictions", required=True, type=Path, help="JSONL returned by an isolated decoder")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    answer_key = json.loads(args.answer_key.read_text(encoding="utf-8"))
    result = evaluate(answer_key, _read_jsonl(args.predictions))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "profile": result["profile"],
        "trial_count": result["prediction_count"],
        "groups": len(result["summaries"]),
        "output": str(args.output),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
