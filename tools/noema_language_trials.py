#!/usr/bin/env python3
"""Generate blind, isolated NOEMA/English/JSON reconstruction packets.

This tool prepares files only. It does not call models or expose the answer key
inside decoder packets. Keep the answer key separate from decoder access.
"""
from __future__ import annotations

import argparse
import json
import random
import secrets
from pathlib import Path
from typing import Any

try:
    from tools.noema_language_target import validate_target
except ModuleNotFoundError:  # direct script execution from the tools directory
    from noema_language_target import validate_target

REPRESENTATIONS = ("controlled_english", "json_compact_canonical", "noema_sx_0_2")
INSTRUCTION = (
    "Reconstruct the message as exactly one JSON object using profile "
    "NOEMA-SEMANTIC-TARGET/0.1. The root must contain exactly: profile, "
    "participants, records. participants is a unique array of participant IDs. "
    "records is an ordered array; preserve the source act order. Each record "
    "must use one type: assertion, open_item, report, adopt, supersede, request, "
    "or reply. assertion/open_item require act_id, speaker, item, author, "
    "proposition. report requires act_id, speaker, item, author, reporter, "
    "endorsement, verification; qualification is optional. adopt requires "
    "act_id, speaker, item, store. supersede requires act_id, speaker, from, "
    "to, store, retain. request requires act_id, speaker, recipient, request. "
    "reply requires act_id, speaker, recipient, in_reply_to, status. Preserve "
    "predicate and relation roles inside proposition objects. Preserve all "
    "alternatives in arrays; use preferred_alternative:null when none is "
    "preferred. Use JSON false only for explicit false; preserve unknown as "
    "the string unknown and not_asserted as the string not_asserted. Preserve "
    "report authorship separately from reporter, and keep local state changes "
    "local. Do not invent facts or add fields. Do not provide explanations or "
    "private reasoning; return only the JSON object."
)


def _json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def build_trials(pilot: dict[str, Any], baselines: dict[str, Any], repeats: int = 1, seed: int | None = None):
    if not isinstance(repeats, int) or isinstance(repeats, bool) or repeats < 1:
        raise ValueError("repeats must be a positive integer")
    pilot_cases = {case["id"]: case for case in pilot.get("cases", [])}
    if len(pilot_cases) != len(pilot.get("cases", [])):
        raise ValueError("pilot contains duplicate case IDs")

    baseline_cases = baselines.get("cases", [])
    by_id = {}
    for case in baseline_cases:
        case_id = case.get("id")
        if not isinstance(case_id, str) or case_id in by_id:
            raise ValueError("baseline case IDs must be unique strings")
        by_id[case_id] = case
    if set(by_id) != set(pilot_cases):
        raise ValueError("baseline and pilot case IDs must match exactly")

    entries = []
    for case_id in sorted(pilot_cases):
        pilot_case = pilot_cases[case_id]
        baseline = by_id[case_id]
        if baseline.get("noema_case_id") != case_id:
            raise ValueError(f"{case_id}: NOEMA fixture reference mismatch")
        try:
            validate_target(baseline.get("gold"))
        except ValueError as error:
            raise ValueError(f"{case_id}: invalid representation-independent target: {error}") from error
        if baseline.get("json_baseline") == baseline.get("gold"):
            raise ValueError(f"{case_id}: JSON input must not be identical to the semantic target")
        if not isinstance(baseline.get("english"), str) or not baseline["english"]:
            raise ValueError(f"{case_id}: missing controlled-English encoding")
        if not isinstance(pilot_case.get("frame"), str) or not pilot_case["frame"]:
            raise ValueError(f"{case_id}: missing NOEMA frame")

        sources = {
            "controlled_english": baseline["english"],
            "json_compact_canonical": _json_text(baseline["json_baseline"]),
            "noema_sx_0_2": pilot_case["frame"],
        }
        for repetition in range(repeats):
            for representation in REPRESENTATIONS:
                entries.append({
                    "case_id": case_id,
                    "repetition": repetition + 1,
                    "representation": representation,
                    "message": sources[representation],
                    "gold": baseline["gold"],
                })

    actual_seed = secrets.randbits(64) if seed is None else seed
    rng = random.Random(actual_seed)
    rng.shuffle(entries)

    packets = []
    answer_key = []
    for index, entry in enumerate(entries, start=1):
        trial_id = f"T{index:05d}"
        packets.append({
            "trial_id": trial_id,
            "instruction": INSTRUCTION,
            "message": entry["message"],
        })
        answer_key.append({
            "trial_id": trial_id,
            "case_id": entry["case_id"],
            "repetition": entry["repetition"],
            "representation": entry["representation"],
            "gold": entry["gold"],
        })

    metadata = {
        "profile": "NOEMA-BLIND-TRIALS/0.1",
        "seed": actual_seed,
        "repeats_per_case_per_representation": repeats,
        "case_count": len(pilot_cases),
        "representation_count": len(REPRESENTATIONS),
        "trial_count": len(packets),
        "representations": list(REPRESENTATIONS),
        "answer_key_separation": "Answer key is a separate file and must not be provided to decoders.",
        "model_execution": "not performed by this generator",
    }
    return packets, answer_key, metadata


def write_trials(pilot: dict[str, Any], baselines: dict[str, Any], output_dir: Path, repeats: int = 1, seed: int | None = None):
    packets, answer_key, metadata = build_trials(pilot, baselines, repeats=repeats, seed=seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "decoder_packets.jsonl").write_text(
        "".join(_json_text(packet) + "\n" for packet in packets), encoding="utf-8"
    )
    (output_dir / "answer_key.json").write_text(
        json.dumps({"metadata": metadata, "trials": answer_key}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (output_dir / "trial_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=1, help="repetitions per case and representation")
    parser.add_argument("--seed", type=int, help="optional reproducibility seed; random seed otherwise")
    parser.add_argument("--output-dir", type=Path, default=Path("experiments/language/generated-trials"))
    args = parser.parse_args()
    root = Path(__file__).parents[1]
    pilot = json.loads((root / "experiments/language/noema-language-pilot-0.1.json").read_text(encoding="utf-8"))
    baselines = json.loads((root / "experiments/language/noema-language-baselines-0.1.json").read_text(encoding="utf-8"))
    metadata = write_trials(pilot, baselines, args.output_dir, args.repeats, args.seed)
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
