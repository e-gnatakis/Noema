# NOEMA Cross-Decoder Agreement 0.1

## Purpose

Measure whether independent decoder systems produce the same structured
interpretation when given the same blind trial message and the same decoding
instruction. This is separate from accuracy against the answer key.

The agreement evaluator compares only observable JSON reconstructions. It does
not request, inspect, or score private chain-of-thought.

## Inputs and controls

Each decoder must have a separate JSONL capture conforming to the existing
`response_template.jsonl` schema. Every capture must:

- contain exactly one stable `model_id`;
- contain exactly one prompt version and SHA-256;
- contain one valid semantic-target reconstruction for every trial ID;
- contain no duplicate trial IDs;
- use the same prompt version and prompt SHA-256 as every other decoder;
- preserve the raw decoder response and execution metadata.

All compared captures must cover exactly the same trial IDs. Incomplete,
invalid, or mismatched captures fail closed. Do not silently drop a failed
trial or substitute a retry. Record failed executions separately and define
any retry policy before running the experiment.

## Metrics

For every unordered decoder pair and every matched trial, the evaluator emits:

- **Exact structural agreement:** both validated target objects are exactly
  equal under the structural scorer's comparison rules.
- **Field precision, recall, and F1:** field-path agreement from
  `tools/noema_language_score.py`.
- **Missing, extra, and mismatched field paths:** a diagnostic of where the
  reconstructions diverge.

Pair summaries report exact agreement rate and mean field precision, recall,
and F1 across the matched trials.

Alternative arrays designated by the structural scorer are order-insensitive;
other arrays preserve order. Therefore, this is a declared structural metric,
not a general theory of semantic equivalence.

## Interpretation

Agreement and correctness are different measurements:

1. Two decoders can agree and both be wrong.
2. Two decoders can differ structurally while preserving a meaning that the
   current target schema cannot represent equivalently.
3. Shared prompt wording can create correlated errors.
4. Results apply only to the tested models, versions, prompts, cases, and
   execution conditions.

For these reasons, report pairwise agreement alongside gold-target accuracy,
schema validity, representation, model/version, and trial coverage. Do not
collapse these into one score or claim language superiority from agreement
alone.

## Run

After independent captures have been completed and validated, run:

```bash
python tools/noema_language_agreement.py \
  --predictions grok=experiments/language/blind-runs/run-001/responses-grok.jsonl \
  --predictions gemini=experiments/language/blind-runs/run-001/responses-gemini.jsonl \
  --predictions claude=experiments/language/blind-runs/run-001/responses-claude.jsonl \
  --predictions qwen=experiments/language/blind-runs/run-001/responses-qwen.jsonl \
  --output experiments/language/blind-runs/run-001/cross-decoder-agreement.json
```

The example paths are illustrative. The command must only be run when those
files actually exist and contain complete, validated captures. The evaluator
does not generate model responses and does not access the private answer key.

## Implementation

- Evaluator: `tools/noema_language_agreement.py`
- Tests: `tests/validation/test_noema_language_agreement.py`
- Output profile: `NOEMA-CROSS-DECODER-AGREEMENT/0.1`

This protocol is a pilot measurement instrument. It has not yet been applied
to a formally captured multi-decoder dataset.
