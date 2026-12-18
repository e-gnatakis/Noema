# NOEMA Run 002 — Raw Response Capture Validator 001

**Status:** Implemented and covered by the Run 002 CI suite. This tool validates capture integrity only; it does not score model outputs.

## Files

- `run002_capture.py`
- `test_run002_capture.py`

## Command

Run from the repository root, once the decoder packet files and one decoder's raw JSONL capture are available:

```bash
python experiments/language/run-002/run002_capture.py \
  --packets /path/to/decoder_packets.jsonl \
  --metadata /path/to/trial_metadata.json \
  --responses /path/to/responses-grok.jsonl \
  --report /path/to/capture-report-grok.json
```

For an intentionally partial capture, add `--allow-partial`. A partial report lists every missing trial ID and sets `complete: false`; it must not be reported as a completed decoder run.

## Checks

The validator checks:

- Packet IDs are present, unique, and consistent with metadata `trial_count`.
- Every captured row has exactly the required protocol fields; unknown fields are rejected.
- Trial IDs belong to the generated packet set and are not duplicated.
- One response file contains exactly one consistent `model_id`.
- `model_version` is either a non-empty observed version string or null.
- Prompt version and SHA-256 match the generated trial metadata.
- Decoding metadata is an object and raw output is preserved as a string.
- Capture timestamps are valid ISO 8601 UTC timestamps with an explicit UTC offset.
- Complete captures contain every expected trial ID unless partial mode is explicitly selected.

The report records the SHA-256 and byte length of the original response file. The tool does not rewrite, normalize, repair, or score the raw response file.

## Integrity boundary

- Keep one raw JSONL file per decoder.
- Preserve refusals, malformed responses, and failures as raw strings.
- Do not silently retry or replace failed attempts.
- Keep answer keys and frozen gold separate from decoder-facing packets.
- Run capture validation before joining trial IDs to the private answer key.
- Preserve the original raw file and its reported digest before scoring.
- A valid capture is not evidence of semantic correctness; scoring is a separate step.
