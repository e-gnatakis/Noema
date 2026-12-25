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
- Every captured row has exactly the required protocol fields; unknown fields are rejected. Duplicate members at any depth, non-finite values and invalid UTF-8 fail parsing.
- Trial IDs belong to the generated packet set and are not duplicated.
- One response file contains exactly one consistent `model_id`, observed `model_version` (including null), and canonical `decoding` object. Mixed known/unknown version or settings belong to separate blocks, not one pooled result.
- `model_version` is either a non-empty observed version string or null.
- Prompt version and SHA-256 match the generated trial metadata.
- Decoding metadata is a finite JSON object and raw output is preserved as a string. Object key order is immaterial.
- Capture timestamps are valid ISO 8601 UTC timestamps with an explicit UTC offset.
- Complete captures contain every expected trial ID unless partial mode is explicitly selected.

Capture Validation 0.3 reports the observed execution conditions and their canonical SHA-256 in addition to the original response file hash and byte length. Batch Score 0.3 propagates both; Model Comparison 0.3 requires recomputation from raw capture artifacts, then displays conditions per model. Legacy 0.1/0.2 batch reports must be regenerated from raw captures, not edited to fabricate metadata. A condition hash checks internal consistency, not provider attestation or equality of hidden settings. The tool parses and hashes the same raw snapshot. The new report must be created exclusively at a previously nonexistent path; aliases and existing paths are rejected. The tool does not rewrite, normalize, repair, or score the raw response file.

## Integrity boundary

- Keep one raw JSONL file per decoder.
- Preserve refusals, malformed responses, and failures as raw strings.
- Do not silently retry or replace failed attempts.
- Keep answer keys and frozen gold separate from decoder-facing packets.
- Run capture validation before joining trial IDs to the private answer key.
- Preserve the original raw file and its reported digest before scoring.
- A valid capture is not evidence of semantic correctness; scoring is a separate step.
