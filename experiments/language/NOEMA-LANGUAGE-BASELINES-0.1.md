# NOEMA Language Baselines 0.1

**Status:** Experimental paired corpus; maintainer semantic audit completed; independent audit remains open.  
**Corpus:** `noema-language-baselines-0.1.json`  
**Paired NOEMA fixtures:** `noema-language-pilot-0.1.json`

## Purpose

This corpus creates a controlled comparison between three representations of the same eight semantic cases:

1. Concise controlled English.
2. Compact typed JSON.
3. The exact NOEMA-SX/0.2 frame from the pilot corpus.

Each case includes a source-independent gold semantic record. The JSON input is a typed source encoding. The gold target is a separate, representation-independent record format (`NOEMA-SEMANTIC-TARGET/0.1`); the JSON input is no longer structurally identical to the target. The English encoding is concise but must preserve every distinction in the gold record. The NOEMA frame is referenced by stable case ID, not rewritten.

## Pairing and fairness

- Every baseline case must map one-to-one to a pilot NOEMA case.
- The gold record is the scoring target, not a decoder prompt.
- All encodings must express the same facts, attribution, stance, uncertainty, alternatives, and state scope.
- Do not award extra credit for details absent from the gold record.
- Do not treat omission as equivalent to unknown, false, or not applicable.
- Do not treat reporting as endorsement or transfer of authorship.
- Preserve unresolved alternatives without selecting a preferred reading.
- Local commitment changes must not be interpreted as global consensus.

The pairings were authored by the project maintainer and audited in `NOEMA-LANGUAGE-SEMANTIC-AUDIT-0.1.md`. The pass found and corrected unsupported English expansions in P01, P02, P04, and P05. This is an internal audit, not an independent external audit.

## Reproducible size measurement

Run:

```bash
python tools/noema_language_metrics.py
```

The script reports UTF-8 byte lengths for:

- Controlled English: exact stored UTF-8 text.
- JSON: compact serialization with UTF-8 non-ASCII characters, recursively sorted keys, and no optional whitespace.
- NOEMA: exact stored SX/0.2 frame.

The metric is representation size only. It is not a model token count, monetary cost, latency measurement, or semantic-quality score. JSON key ordering and whitespace are fixed so repeated runs are comparable.

Token counts must be measured separately with named tokenizer implementations and versions. Do not compare token counts across different tokenizers as if they were the same unit. Latency requires a named parser/runtime, hardware, and measurement procedure.

## First byte-size result

The first reproducible run over the eight paired cases produced:

| Representation | Total UTF-8 bytes | Mean per case |
|---|---:|---:|
| Controlled English | 1,708 | 213.5 |
| Compact canonical JSON | 2,705 | 338.1 |
| NOEMA-SX/0.2 | 2,940 | 367.5 |

After the audited English corrections, the latest measured totals are 1,708 bytes for controlled English, 2,705 for compact JSON, and 2,940 for NOEMA-SX/0.2. NOEMA is **8.7% larger than JSON** and **72.1% larger than controlled English** by UTF-8 byte count. JSON is 58.4% larger than controlled English. The earlier 1,743-byte English result is superseded.

This is a real initial disadvantage for NOEMA's compactness, not a result to hide. It does not yet establish token cost: tokenizer segmentation may differ, and semantic equivalence still needs independent audit. It also does not measure reconstruction accuracy or latency. The current syntax is visibly explicit and repetitive; subsequent optimization should target repeated structural overhead only if blind decoding confirms that its semantic distinctions remain recoverable.

## Blind reconstruction protocol

For each trial, give a decoder exactly one representation (English, JSON, or NOEMA), plus the same output-schema instructions. Do not show the gold record, source encoding, or other representations. Ask for structured reconstruction only; do not request private chain-of-thought.

Score the reconstruction against the gold record:

- exact semantic-field match;
- field-level precision/recall;
- attribution and authorship;
- endorsement/stance;
- verification and uncertainty;
- preservation of every unresolved alternative;
- relation direction and argument roles;
- local versus shared state scope;
- unsupported additions and contradictions.

Randomize representation order and trial identifiers. Keep model, version, system/developer instructions where known, prompt, decoding parameters, and raw structured outputs. Run repeated trials and more than one model before making cross-system claims.

## Structured reconstruction scoring

The first scoring utility is available at `tools/noema_language_score.py`. After a blind decoder has produced a JSON reconstruction, score it against the gold record:

```bash
python tools/noema_language_score.py --gold gold.json --prediction reconstruction.json
```

It reports exact structural match, field-level precision/recall/F1, missing fields, unsupported extra fields, and mismatched values. The scorer treats the explicitly named alternative arrays (`status_alternatives`, `role_map_alternatives`) as order-insensitive, while preserving order for act sequences and other arrays. It distinguishes JSON booleans from integers and keeps `unknown`, `false`, and `not_asserted` distinct.

This is a deterministic structural scorer, not a complete theory of semantic equivalence. Its rules must be reviewed and expanded if later language features introduce other unordered collections, coreference, equivalent paraphrases, or domain-specific normalization. A high score is not proof of correct understanding outside the encoded gold fields.

## Blind trial packet generator

Generate isolated decoder packets and a separate answer key:

```bash
python tools/noema_language_trials.py --repeats 3 --seed 20261215 --output-dir /tmp/noema-blind-run
```

The generator creates:

- `decoder_packets.jsonl`: trial ID, common instruction, and exactly one message. It contains no gold record, case ID, or representation label.
- `answer_key.json`: separate mapping from trial ID to case, repetition, representation, and gold record. Never provide this file to a decoder.
- `trial_metadata.json`: seed, corpus size, repetition count, and protocol metadata.

The default seed is randomly generated and recorded; pass an explicit seed to reproduce the same shuffled trial order. Eight cases × three representations × three repetitions produce 72 packets. The generator prepares files only: it does not call models or claim that a blind evaluation has run.

## Representation-independent semantic target

The former gold records were structurally identical to the JSON input, creating a direct copy-through shortcut. This has been corrected. Gold records now use `NOEMA-SEMANTIC-TARGET/0.1`, a normalized record sequence independent of the three input encodings. JSON remains a typed source representation, not the answer key.

The validator is implemented in `tools/noema_language_target.py`. It checks record types, unique act and item identities, participant declarations, authorship, reporting stance and verification, preservation of unresolved alternatives, local state transitions, and request/reply participant correlation.

This removes exact structural copy-through, but does not guarantee equal decoding difficulty. JSON retains explicit keys and typed values, while English and NOEMA have different conventions. Treat this as a stronger controlled comparison, not a perfect cognitive-equivalence proof.

See `NOEMA-LANGUAGE-SEMANTIC-AUDIT-0.1.md` for the eight-case audit and corrections. The audit is maintainer-authored; independent audit remains open.

## Decision criteria

A representation can be better on one dimension and worse on another. Report a profile rather than a single unqualified winner. In particular:

- semantic fidelity is a hard constraint, not something traded away for shorter output;
- size comparisons are meaningful only after semantic equivalence is audited;
- robustness requires controlled mutations and counterexamples;
- no claim of AI-to-AI interoperability follows from a single model decoding its own preferred format.

## Current evidence and limitations

The corpus now contains eight paired cases and has automated checks for one-to-one mapping, stable NOEMA references, and equality of JSON baseline and gold records. The byte-metrics utility is implemented and covered by tests.

No blind reconstruction has yet been run. No model token counts, monetary cost, or latency results are claimed. No independent audit of the semantic pairings has yet been completed. The eight cases are a small targeted pilot, not a representative sample of all AI communication.
