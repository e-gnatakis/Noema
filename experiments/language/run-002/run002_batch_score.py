#!/usr/bin/env python3
"""Score a validated Run 002 response capture without dropping failed outputs.

Each expected trial is retained and classified as scored, malformed_json,
invalid_target, or missing. Structural scores are conditional on valid target
JSON and are not evidence of semantic equivalence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from run002_capture import read_capture_snapshot
from run002_integrity import strict_file, strict_json, write_new_report
from run002_score import score_run002_reconstruction
from run002_semantic_target import PROFILE, validate_run002_target
from run002_trials import build_trials
from run002_masked import masked_trials, ORIGINAL, FROZEN_GOLD, CORPUS

RUN_DIR = Path(__file__).resolve().parent

BATCH_PROFILE = "NOEMA-RUN-002-BATCH-SCORE/0.3"


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def _verify_generated_mapping(metadata, packet_rows, key_by_id, frozen_gold):
    """Regenerate the trial mapping from the versioned corpus and verify all bindings.

    Comparing gold by case alone cannot detect swapped case/representation assignments.
    The original and masked packet revisions are unchanged.
    """
    if hashlib.sha256(_canonical(frozen_gold).encode("utf-8")).hexdigest() != FROZEN_GOLD:
        raise ValueError("caller gold differs from independently pinned frozen gold")
    corpus = strict_file(RUN_DIR / "representations-0.1.json")
    if hashlib.sha256(_canonical(corpus).encode("utf-8")).hexdigest() != CORPUS:
        raise ValueError("bundled corpus differs from independently pinned corpus")
    revision = metadata.get("packet_revision")
    if revision == "run002-masked-candidate-001":
        packets, key_rows, regenerated = masked_trials()
        if regenerated["packet_set_sha256"] != "f225645c8d962d47f1e873c1fa604d2fbd83d9e52d96eb14627fbbf352cfcb92":
            raise ValueError("masked candidate differs from pinned packet set")
        scope = "masked-candidate-001-not-ratified"
    elif "packet_revision" not in metadata:
        if type(metadata.get("seed")) is not int or metadata["seed"] != 20261217 or type(metadata.get("repeats_per_case_per_representation")) is not int or metadata["repeats_per_case_per_representation"] != 1:
            raise ValueError("nonofficial seed or repetition count: exploratory generation is not admitted for scoring")
        packets, key_rows, regenerated = build_trials(corpus, frozen_gold, RUN_DIR,
                                                        repeats=1, seed=20261217)
        if regenerated["packet_set_sha256"] != ORIGINAL:
            raise ValueError("original packet set differs from Freeze 001")
        scope = "packet-freeze-001"
    else:
        raise ValueError("unsupported Run 002 packet revision")
    if _canonical(metadata) != _canonical(regenerated):
        raise ValueError("trial metadata does not match regenerated corpus and revision")
    if _canonical(packet_rows) != _canonical(packets):
        raise ValueError("decoder packets do not match regenerated trial packets")
    expected = {row["trial_id"]: row for row in key_rows}
    if _canonical(key_by_id) != _canonical(expected):
        raise ValueError("answer-key trial mapping does not match regenerated mapping")
    return scope


def score_capture(
    packets_path: Path,
    metadata_path: Path,
    answer_key_path: Path,
    frozen_gold_path: Path,
    responses_path: Path,
    *,
    allow_partial: bool = False,
) -> dict[str, Any]:
    """Validate capture integrity, then classify and score every expected trial."""
    capture, packet_rows, metadata, response_rows = read_capture_snapshot(
        packets_path, metadata_path, responses_path, allow_partial=allow_partial
    )
    answer_key = strict_file(answer_key_path)
    frozen_gold = strict_file(frozen_gold_path)
    if not isinstance(frozen_gold, dict) or frozen_gold.get("status") != "frozen_maintainer_adjudication":
        raise ValueError("frozen gold file is missing or is not in frozen status")
    frozen_gold_hash = hashlib.sha256(_canonical(frozen_gold).encode("utf-8")).hexdigest()
    if metadata.get("frozen_gold_sha256") != frozen_gold_hash:
        raise ValueError("frozen gold hash does not match trial metadata")
    if not isinstance(answer_key, dict) or set(answer_key) != {"metadata", "trials"}:
        raise ValueError("answer key must contain exactly metadata and trials")
    if _canonical(answer_key["metadata"]) != _canonical(metadata):
        raise ValueError("answer-key metadata does not match trial metadata")
    key_rows = answer_key["trials"]
    if not isinstance(key_rows, list):
        raise ValueError("answer-key trials must be an array")

    expected_ids = [packet["trial_id"] for packet in packet_rows]
    if len(key_rows) != len(expected_ids):
        raise ValueError("answer key must contain exactly one row per generated packet")
    gold_cases = frozen_gold.get("cases")
    if not isinstance(gold_cases, list):
        raise ValueError("frozen gold cases must be an array")
    gold_by_case = {
        case.get("id"): case.get("target")
        for case in gold_cases if isinstance(case, dict)
    }
    if len(gold_by_case) != len(gold_cases):
        raise ValueError("frozen gold case IDs must be unique objects")
    key_by_id: dict[str, dict[str, Any]] = {}
    for row in key_rows:
        if not isinstance(row, dict) or set(row) != {
            "trial_id", "case_id", "repetition", "representation", "gold"
        }:
            raise ValueError("answer-key row has an invalid schema")
        trial_id = row["trial_id"]
        if not isinstance(trial_id, str) or trial_id in key_by_id:
            raise ValueError("answer-key trial IDs must be unique non-empty strings")
        if not isinstance(row["case_id"], str) or not row["case_id"]:
            raise ValueError(f"{trial_id}: case_id must be a non-empty string")
        if not isinstance(row["representation"], str) or not row["representation"]:
            raise ValueError(f"{trial_id}: representation must be a non-empty string")
        if (not isinstance(row["repetition"], int) or isinstance(row["repetition"], bool)
                or row["repetition"] < 1):
            raise ValueError(f"{trial_id}: repetition must be a positive integer")
        if not isinstance(row["gold"], dict) or row["gold"].get("profile") != PROFILE:
            raise ValueError(f"{trial_id}: unexpected or malformed gold target")
        validate_run002_target(row["gold"])
        expected_gold = gold_by_case.get(row["case_id"])
        if expected_gold is None or _canonical(row["gold"]) != _canonical(expected_gold):
            raise ValueError(f"{trial_id}: answer-key gold does not match frozen gold case {row['case_id']}")
        key_by_id[trial_id] = row
    if set(key_by_id) != set(expected_ids):
        raise ValueError("answer-key trial IDs do not match generated packet IDs")

    scoring_scope = _verify_generated_mapping(metadata, packet_rows, key_by_id, frozen_gold)
    responses_by_id = {row["trial_id"]: row for row in response_rows}
    results: list[dict[str, Any]] = []
    summaries: dict[str, dict[str, Any]] = defaultdict(lambda: {
        "expected": 0, "captured": 0, "missing": 0, "malformed_json": 0,
        "invalid_target": 0, "scored": 0, "exact_matches": 0,
        "precision_sum": 0.0, "recall_sum": 0.0, "f1_sum": 0.0,
    })

    for trial_id in expected_ids:
        key = key_by_id[trial_id]
        representation = key["representation"]
        summary = summaries[representation]
        summary["expected"] += 1
        base = {
            "trial_id": trial_id,
            "case_id": key["case_id"],
            "repetition": key["repetition"],
            "representation": representation,
        }
        response = responses_by_id.get(trial_id)
        if response is None:
            summary["missing"] += 1
            results.append({**base, "status": "missing"})
            continue

        summary["captured"] += 1
        raw_output = response["raw_output"]
        raw_hash = hashlib.sha256(raw_output.encode("utf-8")).hexdigest()
        try:
            prediction = strict_json(raw_output)
        except (json.JSONDecodeError, ValueError) as exc:
            summary["malformed_json"] += 1
            results.append({
                **base, "status": "malformed_json", "raw_output_sha256": raw_hash,
                "error": str(exc),
            })
            continue

        try:
            validate_run002_target(prediction)
        except (ValueError, TypeError, KeyError) as exc:
            summary["invalid_target"] += 1
            results.append({
                **base, "status": "invalid_target", "raw_output_sha256": raw_hash,
                "error": str(exc),
            })
            continue

        score = score_run002_reconstruction(key["gold"], prediction)
        summary["scored"] += 1
        summary["exact_matches"] += int(score["exact_match"])
        summary["precision_sum"] += score["precision"]
        summary["recall_sum"] += score["recall"]
        summary["f1_sum"] += score["f1"]
        results.append({
            **base, "status": "scored", "raw_output_sha256": raw_hash,
            "exact_match": score["exact_match"],
            "precision": score["precision"],
            "recall": score["recall"],
            "f1": score["f1"],
            "field_counts": score["field_counts"],
            "missing_fields": score["missing_fields"],
            "extra_fields": score["extra_fields"],
            "mismatched_fields": score["mismatched_fields"],
        })

    representation_summaries: dict[str, Any] = {}
    for representation, summary in sorted(summaries.items()):
        scored = summary["scored"]
        representation_summaries[representation] = {
            **{key: summary[key] for key in (
                "expected", "captured", "missing", "malformed_json",
                "invalid_target", "scored", "exact_matches"
            )},
            "exact_match_rate_among_scored": (
                round(summary["exact_matches"] / scored, 6) if scored else None
            ),
            "mean_precision_among_scored": (
                round(summary["precision_sum"] / scored, 6) if scored else None
            ),
            "mean_recall_among_scored": (
                round(summary["recall_sum"] / scored, 6) if scored else None
            ),
            "mean_f1_among_scored": (
                round(summary["f1_sum"] / scored, 6) if scored else None
            ),
            "scored_denominator_note": (
                "Rates and means use only structurally valid parsed outputs; "
                "malformed, invalid, and missing trials remain separately counted."
            ),
        }

    return {
        "profile": BATCH_PROFILE,
        "valid": True,
        "model_id": capture["model_id"],
        "execution_conditions": capture["execution_conditions"],
        "execution_conditions_sha256": capture["execution_conditions_sha256"],
        "capture_complete": capture["complete"],
        "expected_trials": capture["expected_trials"],
        "captured_trials": capture["captured_trials"],
        "missing_trials": capture["missing_trials"],
        "instruction_sha256": capture["instruction_sha256"],
        "packet_set_sha256": capture["packet_set_sha256"],
        "frozen_gold_sha256": metadata["frozen_gold_sha256"],
        "representation_corpus_sha256": metadata.get("representation_corpus_sha256"),
        "raw_response_sha256": capture["raw_response_sha256"],
        "scoring_method": "NOEMA-RUN-002-STRUCTURAL-SCORE/0.1",
        "scoring_scope": scoring_scope,
        "semantic_equivalence_established": False,
        "representation_summaries": representation_summaries,
        "trial_results": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packets", required=True, type=Path)
    parser.add_argument("--metadata", required=True, type=Path)
    parser.add_argument("--answer-key", required=True, type=Path)
    parser.add_argument("--frozen-gold", required=True, type=Path)
    parser.add_argument("--responses", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--allow-partial", action="store_true")
    args = parser.parse_args()
    report = score_capture(
        args.packets, args.metadata, args.answer_key, args.frozen_gold, args.responses,
        allow_partial=args.allow_partial,
    )
    serialized = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    write_new_report(args.output, serialized)
    print(serialized, end="")


if __name__ == "__main__":
    main()
