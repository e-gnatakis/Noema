# Replayable task and local count receipt

**NOEMA-TASK-RECEIPT/0.1** combines the [explicit task contract](task-contract.md) and [offline count evidence comparison](evidence-count.md) without replacing either. It is an optional practical handoff receipt for a task with one newly appended observed count claim. The caller supplies the task contract and trusted evidence manifest independently of the untrusted candidate append. The verifier consumes exact prior and append SX text and original evidence bytes. No URLs are opened; no model, proof engine or network call is required.

The receipt keeps the structural/task verdict, new-claim binding and local evidence verdict separate. It requires the manifest to identify exactly one newly appended claim. A true, pinned, still-active prior claim cannot make a later false claim pass. If the binding fails, evidence is deliberately not evaluated (`evidence=null`), and the reason is retained. If structural validation passes and the new claim is correctly bound, the count comparison runs **even if the explicit contract fails**, so both failures remain visible. Inactive, uncertain, incompatible, wrong-source and digest-mismatched evidence retain the independent comparator's INCONCLUSIVE status.

The top-level MATCH requires structural and explicit contract success, exact new-claim binding, and independent count MATCH. MISMATCH means there is a known explicit contract or count mismatch; INCONCLUSIVE means no positive match can be established and there is no definite such mismatch (invalid structure is INCONCLUSIVE). Read `issues` and the separate verdicts for mixed conditions. MATCH does not mean an `all-pass` dependency is met; it does not resolve conflicts, authorize an action, authenticate an actor, establish science or truth, or change the prior ledger. The final flags `scientific_truth_verified` and `authorization_established` are always false. A manifest can be wrong or malicious; callers must trust and validate its provenance separately. The verifier checks a bounded local literal metadata count, not scientific claims.

## Exact receipt binding and replay

Input hashes are SHA-256 of exact UTF-8 bytes for the prior and append separately, SHA-256 of exact evidence bytes, and SHA-256 of the canonical contract and manifest JSON *objects*. Original JSON envelope whitespace/key order is not the binding. The canonical JSON encoding used here is precisely Python's `json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")`: no indentation, sorted object keys, preserved array order, JSON escapes and no nonfinite numbers. It is a defined implementation-scoped encoding, not an assertion of RFC 8785 compatibility. The receipt contains a hash of this encoding of its body, excluding the hash field itself. An untrusted party can fabricate a self-hash; this is not a signature, a timestamp, or an authenticity guarantee.

The Python API `build_receipt(prior, append, contract, manifest, evidence_bytes)` returns the receipt. `replay_receipt(expected, ...)` recomputes it from the supplied inputs and compares the *entire* canonical receipt, not a purported self-hash. A replay match means deterministic consistency of inputs and result, including a known MISMATCH or INCONCLUSIVE; it does not transform that result into a success. Retain the original evidence and caller-owned manifest separately, since hashes alone do not enable replay.

```sh
python experiments/discourse-01/task_receipt.py build < input.json
python experiments/discourse-01/task_receipt.py replay < replay-input.json
python -m unittest discover -s experiments/discourse-01 -p test_task_receipt.py -v
```

Build input is an exact JSON object of `prior`, `append`, `contract`, `manifest`, and `evidence_base64` (canonical standard base64 of original bytes). Replay requires one additional key, `expected_receipt`. Build exits 0 MATCH, 1 MISMATCH, 2 INCONCLUSIVE or malformed input; replay exits 0 consistent, 1 inconsistent, 2 malformed input. Both commands keep the underlying receipt status in the output, including when replay succeeds on a previously failed result. Strict JSON, Unicode and bounded input rules apply; malformed inputs have generic stderr and no success object.

## Actual pinned Library metadata handoff

The demo uses the pinned [Library metadata registry](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/bb725b3310dbd913357a23c5457ac4d1336a59c4/registry/discoveries.json) and the existing explicit metadata metric `candidate-registry-records`. Download the exact original bytes to a local file; the demo reads only the explicitly supplied regular file path.

```sh
python experiments/discourse-01/demo_library_receipt.py /path/to/discoveries.json
```

Observed against the actual pinned file (not an invented fixture):

| Control | Contract | New claim binding | Evidence | Receipt |
|---|---|---|---|---|
| Matching 9/9 registry metadata | valid | valid | MATCH | MATCH |
| False 8/9 count | valid | valid | MISMATCH | MISMATCH |
| Extra byte in evidence | valid | valid | INCONCLUSIVE | INCONCLUSIVE |
| True prior claim instead of false appended claim | valid | invalid | not evaluated | INCONCLUSIVE |
| Wrong dependency target and false count | invalid | valid | MISMATCH | MISMATCH |

Exact replay of the matching receipt succeeded. The nine count refers only to the literal registry candidate status at the pinned revision, not nine scientific discoveries. All stages preserve false truth/authority flags; this receipt is not a release gate or an automated action.
