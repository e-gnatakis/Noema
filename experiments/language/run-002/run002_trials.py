#!/usr/bin/env python3
"""Generate isolated blind packets for NOEMA Run 002.

The generator writes decoder packets and a separate answer key. It never calls
models. Do not provide the answer key or frozen gold file to any decoder.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import secrets
from pathlib import Path
from typing import Any

from run002_semantic_target import validate_run002_target

REPRESENTATIONS = ("controlled_english", "json_compact_canonical", "noema_sx_0_2")
INSTRUCTION = (
    "Reconstruct the message as exactly one JSON object using profile "
    "NOEMA-RUN-002-SEMANTIC-TARGET/0.1. The root must contain exactly: "
    "profile, participants, records. participants is a unique array of participant "
    "IDs. records is a non-empty ordered array; preserve source act order. Each "
    "record must be either assertion or open_item. An assertion requires "
    "type, act_id, speaker, item, author, content; complete is optional and must "
    "be a JSON boolean. An open_item requires type, act_id, speaker, item, author, "
    "content, truth_alternatives, preferred_alternative. For this normalized semantic "
    "target, set act_id:null for every record; source act labels are representation- "
    "local syntax and are not part of the shared semantic target. Normalize both record item identifiers and nested item_reference.id values by "
    "removing exactly one leading SX reference marker # when present "
    "(for example, #i1 becomes i1); preserve all remaining identifier characters exactly. "
    "Do not invent or merge IDs. Content is a typed node: "
    "proposition(kind, predicate, roles), event_description(kind, satisfies), "
    "observation_act_description(kind, observer, observed, optional scope), "
    "causal_relation(kind, cause, effect), item_reference(kind, id), "
    "quantity(kind, value, unit), or concept(kind, value). Preserve nested typed "
    "expressions and role attachments. Keep event descriptions distinct from "
    "observation acts and do not invent event identity or cross-record co-reference. "
    "For open_item, preserve every explicit truth alternative; use booleans, and "
    "use preferred_alternative:null when no alternative is preferred. Preserve "
    "unknown as the string unknown; it is not false or an absent identifier. Do not "
    "add unsupported facts or fields. Do not provide explanations or private "
    "reasoning; return only the JSON object."
)


def _json_text(value: Any) -> str:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False
    )


def build_trials(
    corpus: dict[str, Any],
    frozen_gold: dict[str, Any],
    run002_dir: Path,
    repeats: int = 1,
    seed: int | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    if not isinstance(repeats, int) or isinstance(repeats, bool) or repeats < 1:
        raise ValueError("repeats must be a positive integer")
    if corpus.get("profile") != "NOEMA-RUN-002-REPRESENTATIONS/0.1":
        raise ValueError("unsupported Run 002 representation corpus profile")
    if frozen_gold.get("profile") != "NOEMA-RUN-002-GOLD/0.1":
        raise ValueError("unsupported Run 002 gold profile")
    if frozen_gold.get("status") != "frozen_maintainer_adjudication":
        raise ValueError("gold targets must be frozen before packet generation")
    if frozen_gold.get("target_profile") != "NOEMA-RUN-002-SEMANTIC-TARGET/0.1":
        raise ValueError("unexpected Run 002 target profile")

    corpus_cases = corpus.get("cases")
    gold_cases = frozen_gold.get("cases")
    if not isinstance(corpus_cases, list) or not isinstance(gold_cases, list):
        raise ValueError("corpus and gold cases must be arrays")

    by_corpus: dict[str, dict[str, Any]] = {}
    for case in corpus_cases:
        case_id = case.get("id") if isinstance(case, dict) else None
        if not isinstance(case_id, str) or not case_id or case_id in by_corpus:
            raise ValueError("representation case IDs must be unique non-empty strings")
        by_corpus[case_id] = case

    by_gold: dict[str, dict[str, Any]] = {}
    for case in gold_cases:
        case_id = case.get("id") if isinstance(case, dict) else None
        if not isinstance(case_id, str) or not case_id or case_id in by_gold:
            raise ValueError("gold case IDs must be unique non-empty strings")
        by_gold[case_id] = case

    if set(by_corpus) != set(by_gold):
        raise ValueError("representation and frozen-gold case IDs must match exactly")
    if len(by_corpus) != 10:
        raise ValueError("Run 002 requires exactly ten adjudicated cases")

    entries: list[dict[str, Any]] = []
    for case_id in sorted(by_corpus):
        source = by_corpus[case_id]
        gold = by_gold[case_id].get("target")
        if not isinstance(source.get("english"), str) or not source["english"].strip():
            raise ValueError(f"{case_id}: missing controlled-English input")
        if not isinstance(source.get("json_baseline"), dict):
            raise ValueError(f"{case_id}: JSON baseline must be an object")
        if not isinstance(source.get("noema_file"), str) or not source["noema_file"]:
            raise ValueError(f"{case_id}: missing NOEMA fixture path")
        validate_run002_target(gold)

        json_input = source["json_baseline"]
        if _json_text(json_input) == _json_text(gold):
            raise ValueError(f"{case_id}: JSON input must not equal the semantic target")

        fixture_path = run002_dir / source["noema_file"]
        if not fixture_path.is_file():
            raise ValueError(f"{case_id}: NOEMA fixture not found: {fixture_path}")
        noema_input = fixture_path.read_text(encoding="utf-8").strip()
        if not noema_input:
            raise ValueError(f"{case_id}: NOEMA fixture is empty")

        sources = {
            "controlled_english": source["english"],
            "json_compact_canonical": _json_text(json_input),
            "noema_sx_0_2": noema_input,
        }
        for repetition in range(1, repeats + 1):
            for representation in REPRESENTATIONS:
                entries.append({
                    "case_id": case_id,
                    "repetition": repetition,
                    "representation": representation,
                    "message": sources[representation],
                    "gold": gold,
                })

    actual_seed = secrets.randbits(64) if seed is None else seed
    rng = random.Random(actual_seed)
    rng.shuffle(entries)

    packets: list[dict[str, Any]] = []
    answer_key: list[dict[str, Any]] = []
    for index, entry in enumerate(entries, start=1):
        trial_id = f"R2T{index:05d}"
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
        "profile": "NOEMA-RUN-002-BLIND-TRIALS/0.1",
        "seed": actual_seed,
        "repeats_per_case_per_representation": repeats,
        "case_count": len(by_corpus),
        "representation_count": len(REPRESENTATIONS),
        "trial_count": len(packets),
        "representations": list(REPRESENTATIONS),
        "gold_profile": frozen_gold["profile"],
        "target_profile": frozen_gold["target_profile"],
        "instruction_sha256": hashlib.sha256(INSTRUCTION.encode("utf-8")).hexdigest(),
        "packet_set_sha256": hashlib.sha256(("".join(_json_text(packet) + "\n" for packet in packets)).encode("utf-8")).hexdigest(),
        "representation_corpus_sha256": hashlib.sha256(_json_text(corpus).encode("utf-8")).hexdigest(),
        "frozen_gold_sha256": hashlib.sha256(_json_text(frozen_gold).encode("utf-8")).hexdigest(),
        "answer_key_separation": "answer_key.json is private scoring material and must never be provided to decoders",
        "model_execution": "not performed by this generator",
    }
    return packets, answer_key, metadata


def write_trials(
    corpus: dict[str, Any],
    frozen_gold: dict[str, Any],
    run002_dir: Path,
    output_dir: Path,
    repeats: int = 1,
    seed: int | None = None,
) -> dict[str, Any]:
    packets, answer_key, metadata = build_trials(
        corpus, frozen_gold, run002_dir, repeats=repeats, seed=seed
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "decoder_packets.jsonl").write_text(
        "".join(_json_text(packet) + "\n" for packet in packets),
        encoding="utf-8",
    )
    (output_dir / "answer_key.json").write_text(
        json.dumps({"metadata": metadata, "trials": answer_key}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (output_dir / "trial_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--output-dir", type=Path, default=Path("/tmp/noema-run-002"))
    args = parser.parse_args()

    run002_dir = Path(__file__).resolve().parent
    corpus = json.loads((run002_dir / "representations-0.1.json").read_text(encoding="utf-8"))
    frozen_gold = json.loads((run002_dir / "gold-targets-0.1.json").read_text(encoding="utf-8"))
    metadata = write_trials(
        corpus, frozen_gold, run002_dir, args.output_dir,
        repeats=args.repeats, seed=args.seed
    )
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
