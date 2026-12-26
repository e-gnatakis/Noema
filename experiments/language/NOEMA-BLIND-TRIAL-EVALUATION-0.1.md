# NOEMA Blind Trial Evaluation 0.1

**Status:** Experimental evaluation procedure; not a language standard.

## Purpose

This procedure turns completed blind decoder responses into reproducible, inspectable scores. It does not execute models. A separate isolated decoder must receive only the trial packet, not the answer key or another representation of the same case.

## Generate decoder packets

From the repository root:

```bash
python tools/noema_language_trials.py --repeats 3 --seed 20261215 --output-dir experiments/language/generated-trials/run-001
```

The output directory contains:
- `decoder_packets.jsonl`: the only file supplied to the decoder;
- `answer_key.json`: private scoring material; never supply it to a decoder;
- `trial_metadata.json`: reproducibility metadata.

Each packet contains a trial ID, the common reconstruction instruction, and exactly one input representation. It does not expose case IDs, representation labels, or gold records.

## Record decoder responses

Save one JSONL object per packet. Preserve the decoder's raw JSON response as a string. Every row must contain exactly:

- `trial_id`
- `model_id` and `model_version`
- `prompt_version` and `prompt_sha256`
- `decoding` (object containing the actual decoding settings)
- `timestamp_utc` (ISO 8601 timestamp with UTC offset)
- `raw_output` (unmodified response text containing the structured target JSON)

Do not request private chain-of-thought. Record only the observable structured answer and execution metadata. Use the same model, prompt, and decoding configuration across representations within a comparison block. If any setting changes, treat it as a separate block.

## Evaluate

After collecting every prediction, run:

```bash
python tools/noema_language_evaluate.py \
  --answer-key experiments/language/generated-trials/run-001/answer_key.json \
  --predictions experiments/language/generated-trials/run-001/predictions.jsonl \
  --output experiments/language/generated-trials/run-001/results.json
```

The evaluator:
- rejects duplicate, unknown, and missing trial IDs;
- requires exact prediction-row metadata and a valid prompt SHA-256;
- checks that timestamps are explicit UTC timestamps;
- parses and validates every decoder output against `NOEMA-SEMANTIC-TARGET/0.1`;
- scores each output with the existing structural scorer;
- reports exact-match rate and mean field precision, recall, and F1 per model/prompt/decoding-configuration/representation group;
- retains the raw response and per-trial score for audit. Different decoding configurations are never pooled into one aggregate.

The evaluator must receive the answer key only after decoder responses have been finalized and frozen. Do not edit outputs after seeing scores without preserving the original run.

## Interpretation limits

- This is structural scoring against a maintainer-authored eight-case target, not a complete theory of semantic equivalence.
- Exact match and field F1 are pilot metrics; they do not prove general language understanding.
- Repeated trials are not independent if model sampling, hidden state, or session context is shared.
- Cross-model conclusions require genuinely isolated runs, recorded model versions, controlled prompts/settings, and repeated cases.
- UTF-8 byte size is not tokenizer cost. Token counts and latency require model-specific measurements.
- A generated packet set or evaluator test is not a completed model trial. Report trials only when raw decoder outputs and execution metadata exist.
