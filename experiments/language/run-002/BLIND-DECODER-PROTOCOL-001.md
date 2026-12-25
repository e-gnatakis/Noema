# NOEMA Run 002 — Blind Decoder Protocol 001

**Status:** Internal operational protocol for the frozen maintainer-adjudicated ten-case corpus. No model responses have been collected by this protocol yet.

## Frozen inputs

- Source cases and paired encodings: `representations-0.1.json`
- Frozen maintainer gold: `gold-targets-0.1.json`
- Gold decision record: `GOLD-ADJUDICATION-001.md`
- Packet generator: `run002_trials.py`
- Target validator and scorer: `run002_semantic_target.py`, `run002_score.py`

The gold is frozen for this experiment, not an external certification or public NOEMA standard. Do not silently edit it after model outputs have been seen.

## Generate the packets

From the repository root:

```bash
python experiments/language/run-002/run002_trials.py \
  --repeats 1 \
  --seed 20261217 \
  --output-dir /tmp/noema-run-002
```

One repetition produces 10 cases × 3 representations = **30 packets per decoder**. The output directory contains:

- `decoder_packets.jsonl`: the only file supplied to decoders;
- `answer_key.json`: private scoring material; never supply it to decoders;
- `trial_metadata.json`: seed, corpus/gold/prompt hashes, and protocol metadata.

The generator writes files only. It does not call models.

## Normalized identifier policy (instruction 0.2)

The shared decoder instruction is versioned as `NOEMA-RUN-002-INSTRUCTION/0.2`. It requires `act_id: null` for every record because source act labels are representation-local syntax. It removes exactly one leading SX reference marker `#` from both record `item` fields and nested `item_reference.id` values (for example, `#i1` becomes `i1`). All remaining identifier characters are preserved exactly. The capture validator accepts only prompt version 0.2; instruction 0.1 outputs must not be mixed into this run.

## Isolation requirements

Before using a provider/account configuration, apply [CONTEXT-ISOLATION-ADDENDUM-001.md](CONTEXT-ISOLATION-ADDENDUM-001.md). A fresh conversation alone is not proof of account-context isolation. Record unavailable or uninspectable provider controls as unknown; do not retroactively label earlier exploratory outputs as contaminated or strictly isolated.

1. Use a fresh independent conversation for every packet. Do not run multiple packets in one conversation.
2. Submit the packet's instruction and message verbatim. Do not paraphrase, coach, repair, or retry a response silently.
3. Do not expose the answer key, frozen gold, case names, representation labels, other packets, or alternate encodings of the same case.
4. Ask for the structured target only. Do not request private chain-of-thought.
5. Keep the same instruction and execution conditions across the three representations within a model block.
6. Record provider/model identity and version as actually exposed by the interface. Do not guess hidden model versions or decoding parameters.
7. Preserve refusals, malformed JSON, rate limits, timeouts, and other failures as raw outcomes. Do not silently replace them with a different model or a paid API.

The current planned matched comparison uses three decoders: Grok, Gemini, and Claude. Qwen is excluded by the operator's explicit choice. At one repetition this is 30 packets per decoder, 90 total response attempts. If any decoder cannot complete the full set, report its missing/failed trials rather than pretending the design is balanced. Do not add a decoder or substitute a provider without recording a versioned protocol change.

## Raw response capture

Keep one separate JSONL file per decoder, for example:

- `responses-grok.jsonl`
- `responses-gemini.jsonl`
- `responses-claude.jsonl`

Each line must be one JSON object with exactly these fields:

```json
{
  "trial_id": "R2T00001",
  "model_id": "provider/model-as-displayed",
  "model_version": "exact-version-or-null",
  "prompt_version": "NOEMA-RUN-002-INSTRUCTION/0.2",
  "prompt_sha256": "64-character instruction SHA-256 from trial_metadata.json",
  "packet_sha256": "64-character SHA-256 of the exact trial packet object",
  "decoding": {},
  "timestamp_utc": "2026-12-17T17:00:00Z",
  "raw_output": "exact unmodified model response"
}
```

- `trial_id` must match exactly one generated packet.
- `prompt_sha256` must match the shared instruction hash in `trial_metadata.json`.
- `packet_sha256` must match the SHA-256 of that exact packet (`trial_id`, `instruction`, and `message`) serialized as UTF-8 canonical compact JSON with sorted keys.
- `model_id` records the model/provider label actually shown.
- `model_version` is null if the interface does not expose it.
- `decoding` records actual settings. For a UI that exposes none, use an explicit object such as `{"interface":"web_ui","settings_exposed":false}`; do not infer temperature or sampling settings.
- `timestamp_utc` must be the actual capture time in ISO 8601 UTC.
- `raw_output` is an unmodified string, including malformed output or refusal text.
- If token counts or latency are not exposed, record null in a separate metadata extension; never estimate them.

Do not put the answer key in the response directory or share it with a decoder. Keep it private until all raw response files are complete and frozen.

## Freeze before scoring

For each decoder file:

1. Confirm exactly one row per attempted trial ID.
2. Preserve the original raw file unchanged.
3. Compute and record its SHA-256 digest.
4. Validate metadata and raw JSON structure.
5. Only after capture is complete, join trial IDs to the private answer key and score.

A partial capture is still useful, but it must be labelled partial. Do not claim a completed 30-trial decoder run unless all 30 outcomes are present and accounted for.


## Validate and freeze each raw capture

The repository includes `run002_capture.py`. After each decoder's JSONL file is collected, validate it against the exact generated packet list and trial metadata before scoring:

```bash
python experiments/language/run-002/run002_capture.py \
  --packets /path/to/decoder_packets.jsonl \
  --metadata /path/to/trial_metadata.json \
  --responses /path/to/responses-grok.jsonl \
  --report /path/to/responses-grok.capture-report.json
```

The default mode requires complete coverage of every generated trial. For an intentionally partial capture, add `--allow-partial`; the report lists missing trial IDs and must remain labelled partial. The validator rejects duplicate/unknown IDs, schema drift, mixed model IDs, mixed observed model versions or decoding configurations, nonfinite decoding values, instruction-hash mismatch, packet-set or per-trial packet-hash mismatch, and non-UTC timestamps. The packet-set hash in `trial_metadata.json` anchors the complete generated packet file, including every message, not just the shared instruction. It computes a SHA-256 digest over the original response-file bytes and does not modify or score the file. Keep the report beside the immutable raw capture. Repeat independently for each decoder file. A mixed condition capture is not eligible for pooling: preserve the unmodified raw file and derive separately documented blocks. Unknown model version remains null and unexposed settings remain unexposed; do not guess. Capture, batch-score and comparison report profiles 0.3 preserve recorded conditions. Strict JSON rejects duplicate members at every depth; duplicate members inside a raw decoder response are counted as malformed JSON, never repaired. Reports must be written at new paths. Regenerate legacy reports from original captures. The score and comparison tools admit only independently pinned Freeze 001 or Masked Candidate 001; the latter remains unratified. Model comparison requires the raw captures and recomputes every supplied report rather than trusting its self-declared scores.

## Scoring

Use `run002_score.py` to score an individual structured reconstruction against its frozen target. It reports exact match, field precision/recall/F1, missing fields, extra fields, and mismatches.

Structural scoring is not a full semantic-equivalence theory. Invalid output should be recorded as invalid rather than manually repaired before scoring. Any manual adjudication must preserve the raw response and be reported separately.

## Current status

- Gold targets: frozen by internal maintainer adjudication.
- SX parser/frame/experimental-lexicon checks: passed.
- Baseline Run 002 unit tests and repository validation passed in CI before the identifier-normalization correction.
- Instruction 0.2 on PR #33: CI passed (105 focused Run 002 tests and 238 existing validation tests); the 30-packet set is generated and frozen in `PACKET-FREEZE-001.md`.
- Decoder packets: 30 Instruction 0.2 packets generated, hash-verified, and frozen; see `PACKET-FREEZE-001.md`.
- External model execution under instruction 0.2: not yet performed; the 30 packets are ready for blind decoding.
- Response capture and scoring: not performed.
