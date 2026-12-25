#!/usr/bin/env python3
"""Compare independently generated Run 002 batch-score reports.

Reports must share the exact instruction, packet set, frozen gold, corpus, and
trial mapping. Cross-model comparisons are descriptive structural comparisons,
not evidence of semantic equivalence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from run002_batch_score import BATCH_PROFILE, score_capture, _canonical
from run002_integrity import strict_file, write_new_report
from run002_capture import canonical_execution_conditions
COMPARE_PROFILE = "NOEMA-RUN-002-MODEL-COMPARISON/0.3"
STATUSES = {"scored", "malformed_json", "invalid_target", "missing"}
FINGERPRINTS = (
    "instruction_sha256", "packet_set_sha256", "frozen_gold_sha256",
    "representation_corpus_sha256",
)


def _load(path: Path) -> dict[str, Any]:
    value = strict_file(path)
    if not isinstance(value, dict):
        raise ValueError(f"{path}: report must be a JSON object")
    return value


def compare_reports(reports: list[dict[str, Any]], *, packets_path: Path,
                    metadata_path: Path, answer_key_path: Path, frozen_gold_path: Path,
                    responses_paths: list[Path], allow_partial: bool = False) -> dict[str, Any]:
    """Admit only full reports recomputed from archived artifacts and frozen inputs.

    This detects report tampering; it cannot authenticate a fabricated raw capture.
    """
    if len(reports) < 2:
        raise ValueError("at least two model reports are required")
    if len(reports) != len(responses_paths):
        raise ValueError("one archived response file is required per report")
    verified = []
    for report, response_path in zip(reports, responses_paths, strict=True):
        if not isinstance(report, dict) or report.get("profile") != BATCH_PROFILE:
            raise ValueError("each input must be a valid Run 002 batch-score report 0.3")
        expected = score_capture(packets_path, metadata_path, answer_key_path,
                                 frozen_gold_path, response_path, allow_partial=allow_partial)
        if _canonical(report) != _canonical(expected):
            raise ValueError("report differs from recomputed archived capture score")
        verified.append(expected)
    reports = verified
    model_ids: set[str] = set()
    reference_fingerprints: dict[str, Any] | None = None
    reference_trials: dict[str, tuple[Any, ...]] | None = None
    normalized: list[dict[str, Any]] = []

    for report in reports:
        if report.get("profile") != BATCH_PROFILE or report.get("valid") is not True:
            raise ValueError("each input must be a valid Run 002 batch-score report")
        model_id = report.get("model_id")
        if not isinstance(model_id, str) or not model_id.strip() or model_id in model_ids:
            raise ValueError("model IDs must be unique non-empty strings")
        model_ids.add(model_id)
        conditions = report.get("execution_conditions")
        canonical = canonical_execution_conditions(conditions)
        conditions_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        if conditions_hash != report.get("execution_conditions_sha256"):
            raise ValueError(f"{model_id}: execution condition hash does not match metadata")
        fingerprints = {key: report.get(key) for key in FINGERPRINTS}
        if any(not isinstance(value, str) or not value for value in fingerprints.values()):
            raise ValueError(f"{model_id}: report is missing experiment fingerprints")
        if reference_fingerprints is None:
            reference_fingerprints = fingerprints
        elif fingerprints != reference_fingerprints:
            raise ValueError(f"{model_id}: experiment fingerprints do not match other reports")

        rows = report.get("trial_results")
        if not isinstance(rows, list) or len(rows) != report.get("expected_trials"):
            raise ValueError(f"{model_id}: trial_results must cover every expected trial")
        trial_map: dict[str, dict[str, Any]] = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"{model_id}: malformed trial result")
            trial_id = row.get("trial_id")
            if not isinstance(trial_id, str) or not trial_id or trial_id in trial_map:
                raise ValueError(f"{model_id}: trial IDs must be unique non-empty strings")
            if row.get("status") not in STATUSES:
                raise ValueError(f"{model_id}/{trial_id}: unsupported result status")
            if not isinstance(row.get("case_id"), str) or not isinstance(row.get("representation"), str):
                raise ValueError(f"{model_id}/{trial_id}: missing case or representation mapping")
            repetition = row.get("repetition")
            if not isinstance(repetition, int) or isinstance(repetition, bool) or repetition < 1:
                raise ValueError(f"{model_id}/{trial_id}: invalid repetition")
            if row["status"] == "scored":
                if type(row.get("exact_match")) is not bool:
                    raise ValueError(f"{model_id}/{trial_id}: scored result needs exact_match boolean")
                for metric in ("precision", "recall", "f1"):
                    value = row.get(metric)
                    if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 1:
                        raise ValueError(f"{model_id}/{trial_id}: {metric} must be in [0,1]")
            trial_map[trial_id] = row

        mapping = {
            trial_id: (row["case_id"], row["repetition"], row["representation"])
            for trial_id, row in trial_map.items()
        }
        if reference_trials is None:
            reference_trials = mapping
        elif mapping != reference_trials:
            raise ValueError(f"{model_id}: trial-to-case/representation mapping differs")
        normalized.append({"model_id": model_id, "trials": trial_map,
                           "execution_conditions": json.loads(canonical),
                           "execution_conditions_sha256": conditions_hash})

    assert reference_trials is not None
    representations = sorted({value[2] for value in reference_trials.values()})
    by_model: dict[str, Any] = {}
    for model in normalized:
        model_id = model["model_id"]
        per_rep: dict[str, Any] = {}
        for representation in representations:
            rows = [
                model["trials"][trial_id]
                for trial_id, mapping in reference_trials.items()
                if mapping[2] == representation
            ]
            counts = {status: sum(row["status"] == status for row in rows) for status in sorted(STATUSES)}
            scored = [row for row in rows if row["status"] == "scored"]
            per_rep[representation] = {
                "expected": len(rows),
                **counts,
                "exact_matches": sum(row["exact_match"] for row in scored),
                "exact_match_rate_among_scored": (
                    round(sum(row["exact_match"] for row in scored) / len(scored), 6)
                    if scored else None
                ),
                "mean_f1_among_scored": (
                    round(sum(row["f1"] for row in scored) / len(scored), 6)
                    if scored else None
                ),
            }
        by_model[model_id] = per_rep

    cross_model: dict[str, Any] = {}
    for representation in representations:
        relevant_ids = [
            trial_id for trial_id, mapping in reference_trials.items()
            if mapping[2] == representation
        ]
        all_scored = []
        partial_scored = 0
        for trial_id in relevant_ids:
            scored_rows = [
                model["trials"][trial_id] for model in normalized
                if model["trials"][trial_id]["status"] == "scored"
            ]
            if len(scored_rows) == len(normalized):
                all_scored.append(scored_rows)
            elif scored_rows:
                partial_scored += 1
        exact_consensus = 0
        exact_disagreement = 0
        pairwise_f1_differences: list[float] = []
        for scored_rows in all_scored:
            exact_values = {row["exact_match"] for row in scored_rows}
            if len(exact_values) == 1:
                exact_consensus += 1
            else:
                exact_disagreement += 1
            for i, left in enumerate(scored_rows):
                for right in scored_rows[i + 1:]:
                    pairwise_f1_differences.append(abs(left["f1"] - right["f1"]))
        cross_model[representation] = {
            "expected_trials": len(relevant_ids),
            "scored_by_every_model": len(all_scored),
            "partially_scored_trials": partial_scored,
            "exact_match_consensus_trials": exact_consensus,
            "exact_match_disagreement_trials": exact_disagreement,
            "mean_pairwise_absolute_f1_difference": (
                round(sum(pairwise_f1_differences) / len(pairwise_f1_differences), 6)
                if pairwise_f1_differences else None
            ),
            "interpretation_note": (
                "Agreement and score differences are structural comparisons against "
                "the same maintainer-adjudicated targets; they do not prove semantic equivalence."
            ),
        }

    return {
        "profile": COMPARE_PROFILE,
        "valid": True,
        "model_ids": sorted(model_ids),
        "experiment_fingerprints": reference_fingerprints,
        "scoring_scope": reports[0]["scoring_scope"],
        "raw_captures_recomputed": True,
        "raw_response_sha256_by_model": {report["model_id"]: report["raw_response_sha256"] for report in reports},
        "provider_authentication_established": False,
        "expected_trials": len(reference_trials),
        "models": by_model,
        "execution_conditions_by_model": {
            model["model_id"]: {
                "execution_conditions": model["execution_conditions"],
                "execution_conditions_sha256": model["execution_conditions_sha256"],
            } for model in normalized
        },
        "execution_conditions_note": (
            "Recorded settings are checked for consistency within a model block. "
            "They do not establish which hidden settings were used, nor equality across providers."
        ),
        "cross_model": cross_model,
        "semantic_equivalence_established": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", nargs="+", required=True, type=Path)
    parser.add_argument("--packets", required=True, type=Path)
    parser.add_argument("--metadata", required=True, type=Path)
    parser.add_argument("--answer-key", required=True, type=Path)
    parser.add_argument("--frozen-gold", required=True, type=Path)
    parser.add_argument("--responses", nargs="+", required=True, type=Path,
                        help="raw captures in corresponding --reports order")
    parser.add_argument("--allow-partial", action="store_true")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = compare_reports([_load(path) for path in args.reports], packets_path=args.packets,
                             metadata_path=args.metadata, answer_key_path=args.answer_key,
                             frozen_gold_path=args.frozen_gold, responses_paths=args.responses,
                             allow_partial=args.allow_partial)
    serialized = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    write_new_report(args.output, serialized)
    print(serialized, end="")


if __name__ == "__main__":
    main()
