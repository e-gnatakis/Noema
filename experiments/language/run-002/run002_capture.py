#!/usr/bin/env python3
"""Validate and freeze metadata for one NOEMA Run 002 decoder response JSONL.

The raw response file is read-only: this tool never edits, normalizes, or repairs it.
It emits a separate JSON report containing the original file's SHA-256 digest.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = {
    "trial_id", "model_id", "model_version", "prompt_version",
    "prompt_sha256", "packet_sha256", "decoding", "timestamp_utc", "raw_output",
}
PROMPT_VERSION = "NOEMA-RUN-002-INSTRUCTION/0.2"
TRIALS_PROFILE = "NOEMA-RUN-002-BLIND-TRIALS/0.1"


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def canonical_execution_conditions(conditions: Any) -> str:
    """Canonical representation of observed condition metadata, not hidden settings."""
    if not isinstance(conditions, dict) or set(conditions) != {"model_version", "decoding"}:
        raise ValueError("execution_conditions must contain model_version and decoding")
    version = conditions["model_version"]
    if version is not None and (not isinstance(version, str) or not version.strip()):
        raise ValueError("model_version must be a non-empty observed string or null")
    if not isinstance(conditions["decoding"], dict):
        raise ValueError("decoding must be an object")
    try:
        return _canonical_json(conditions)
    except (ValueError, TypeError) as exc:
        raise ValueError("decoding must contain finite JSON values") from exc


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw_line.strip():
            raise ValueError(f"line {line_number}: blank lines are not allowed")
        try:
            value = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"line {line_number}: invalid JSON: {exc.msg}") from exc
        if not isinstance(value, dict):
            raise ValueError(f"line {line_number}: each row must be a JSON object")
        rows.append(value)
    return rows


def validate_capture(
    packets_path: Path,
    metadata_path: Path,
    responses_path: Path,
    *,
    allow_partial: bool = False,
) -> dict[str, Any]:
    """Validate response rows against decoder packets and trial metadata."""
    packets = _read_jsonl(packets_path)
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if not isinstance(metadata, dict) or metadata.get("profile") != TRIALS_PROFILE:
        raise ValueError("unsupported or missing Run 002 trial metadata profile")
    if metadata.get("instruction_sha256") is None:
        raise ValueError("trial metadata is missing instruction_sha256")
    packet_bytes = ("".join(_canonical_json(packet) + "\n" for packet in packets)).encode("utf-8")
    packet_set_sha256 = hashlib.sha256(packet_bytes).hexdigest()
    if metadata.get("packet_set_sha256") != packet_set_sha256:
        raise ValueError("decoder packet set hash does not match trial metadata")

    expected_ids = [packet.get("trial_id") for packet in packets]
    if (not packets or any(not isinstance(value, str) or not value for value in expected_ids)
            or len(expected_ids) != len(set(expected_ids))):
        raise ValueError("decoder packets must contain unique non-empty trial IDs")
    if metadata.get("trial_count") != len(expected_ids):
        raise ValueError("metadata trial_count does not match decoder packet count")

    rows = _read_jsonl(responses_path)
    if not rows:
        raise ValueError("response capture must contain at least one row")

    expected_set = set(expected_ids)
    packet_hashes = {}
    instruction_hashes: set[str] = set()
    for packet in packets:
        if set(packet) != {"trial_id", "instruction", "message"}:
            raise ValueError("decoder packets must contain exactly trial_id, instruction, and message")
        if not isinstance(packet["instruction"], str) or not isinstance(packet["message"], str):
            raise ValueError("decoder packet instruction and message must be strings")
        instruction_hashes.add(hashlib.sha256(packet["instruction"].encode("utf-8")).hexdigest())
        packet_hashes[packet["trial_id"]] = hashlib.sha256(_canonical_json(packet).encode("utf-8")).hexdigest()
    if len(instruction_hashes) != 1 or metadata["instruction_sha256"] not in instruction_hashes:
        raise ValueError("instruction hash does not match the shared decoder packet instruction")
    seen: set[str] = set()
    model_ids: set[str] = set()
    block_conditions: str | None = None
    block_version: str | None = None
    for index, row in enumerate(rows, 1):
        missing = REQUIRED_FIELDS - set(row)
        extra = set(row) - REQUIRED_FIELDS
        if missing:
            raise ValueError(f"line {index}: missing fields: {', '.join(sorted(missing))}")
        if extra:
            raise ValueError(f"line {index}: unsupported fields: {', '.join(sorted(extra))}")

        trial_id = row["trial_id"]
        if not isinstance(trial_id, str) or trial_id not in expected_set:
            raise ValueError(f"line {index}: unknown trial_id")
        if trial_id in seen:
            raise ValueError(f"line {index}: duplicate trial_id {trial_id}")
        seen.add(trial_id)

        model_id = row["model_id"]
        if not isinstance(model_id, str) or not model_id.strip():
            raise ValueError(f"line {index}: model_id must be a non-empty string")
        model_ids.add(model_id)

        version = row["model_version"]
        if version is not None and (not isinstance(version, str) or not version.strip()):
            raise ValueError(f"line {index}: model_version must be a non-empty string or null")
        if row["prompt_version"] != PROMPT_VERSION:
            raise ValueError(f"line {index}: unexpected prompt_version")
        if row["prompt_sha256"] != metadata["instruction_sha256"]:
            raise ValueError(f"line {index}: prompt_sha256 does not match trial metadata")
        if row["packet_sha256"] != packet_hashes[trial_id]:
            raise ValueError(f"line {index}: packet_sha256 does not match the exact decoder packet")
        conditions = canonical_execution_conditions({"model_version": version, "decoding": row["decoding"]})
        if block_conditions is None:
            block_conditions = conditions
            block_version = version
        elif version != block_version:
            raise ValueError("one response file must contain one consistent model_version")
        elif conditions != block_conditions:
            raise ValueError("one response file must contain one consistent decoding configuration")
        if not isinstance(row["raw_output"], str):
            raise ValueError(f"line {index}: raw_output must be the exact response string")

        timestamp = row["timestamp_utc"]
        if not isinstance(timestamp, str):
            raise ValueError(f"line {index}: timestamp_utc must be an ISO 8601 string")
        try:
            parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"line {index}: timestamp_utc is not valid ISO 8601") from exc
        if parsed.tzinfo is None or parsed.utcoffset() != timedelta(0):
            raise ValueError(f"line {index}: timestamp_utc must explicitly use UTC")

    if len(model_ids) != 1:
        raise ValueError("one response file must contain exactly one consistent model_id")

    missing_ids = sorted(expected_set - seen)
    if missing_ids and not allow_partial:
        raise ValueError(f"capture is incomplete: {len(missing_ids)} trial(s) missing")

    raw_bytes = responses_path.read_bytes()
    assert block_conditions is not None
    return {
        "profile": "NOEMA-RUN-002-CAPTURE-VALIDATION/0.2",
        "valid": True,
        "complete": not missing_ids,
        "expected_trials": len(expected_ids),
        "captured_trials": len(rows),
        "missing_trials": missing_ids,
        "model_id": next(iter(model_ids)),
        "execution_conditions": json.loads(block_conditions),
        "execution_conditions_sha256": hashlib.sha256(block_conditions.encode("utf-8")).hexdigest(),
        "instruction_sha256": metadata["instruction_sha256"],
        "packet_set_sha256": packet_set_sha256,
        "raw_response_file": str(responses_path),
        "raw_response_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "raw_response_bytes": len(raw_bytes),
        "raw_file_modified": False,
        "scoring_performed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packets", required=True, type=Path)
    parser.add_argument("--metadata", required=True, type=Path)
    parser.add_argument("--responses", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--allow-partial", action="store_true")
    args = parser.parse_args()

    report = validate_capture(
        args.packets, args.metadata, args.responses,
        allow_partial=args.allow_partial,
    )
    args.report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
