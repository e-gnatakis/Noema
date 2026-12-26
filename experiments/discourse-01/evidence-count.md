# Offline pinned metadata count comparison

**NOEMA-LOCAL-COUNT/0.1** is an optional separate verifier for one active, certain, observed count claim in a valid NOEMA-DISCOURSE ledger. It compares a precise, caller-defined count against exact local JSON evidence bytes. Unlike the [task contract](task-contract.md), it actually computes a bounded observed value. It is not a scientific proof engine, a source-identity verifier, a general data validator or a gate that grants authority.

The caller supplies a trusted manifest independently of the untrusted transcript, and exact evidence bytes. The manifest binds an active claim ID, an expected HTTPS source-reference string, SHA-256 digest, scope dimension and target, metric and unit, top-level collection name, identity field, and a literal string filter field/value. The claim must cite exactly one source with the given URL. The verifier never opens that URL. If the bytes match the caller's digest, it loads strict JSON, requires a root object and selected array of objects, checks unique nonempty string record IDs and string filter values (nonblank, up to 1,024 characters, no ASCII controls or surrogate code points), then calculates the count of exact literal matches and total array length. The sample scope is registry metadata, not scientific truth. Multiple evidence sources, arbitrary expressions, external source retrieval, typed numeric comparisons, schemas, record identities beyond caller-provided ID field and proof checking are outside this version.

A digest match proves equality with the caller-supplied digest, not that the caller chose the right bytes or that the represented observations are true. A source URL match is merely a ledger binding, not authenticated authorship. Literal equality does not normalize Unicode, and a count match may coexist with a live recorded conflict; it does not resolve that conflict. The manifest's metric label and predicate mapping are caller-defined; this layer does not infer a meaning from the metric or verify the source's full schema. Do not construct the manifest from an untrusted candidate's supplied digest, count or labels. Combine it with a genuinely task-derived contract when verifying both task semantics and computed value. Compare actual independent evidence; do not inject expected answers into a task contract.

The returned object includes the exact manifest binding and separate fields for structural validity, source binding, digest match, reported/computed count and count match. Status `MATCH` says the two count pairs agree for that exact selected data, `MISMATCH` says they disagree, and `INCONCLUSIVE` covers missing/inactive/uncertain or inapplicable claim, source mismatch, hash mismatch, malformed data or invalid transcript. False intermediate flags may signify a stage was not reached; read the reason. A legitimate 0/0 count can match without establishing an all-pass dependency. Even on MATCH, `scientific_truth_verified=false` and `authorization_established=false`. The current layer does not promote or alter ledger dependencies, prove any research result, or verify AXIOM proof artifacts.

## Run locally

The Python API is `verify_count(transcript, manifest, evidence_bytes)`. The stdin CLI accepts a JSON object with exact keys `transcript`, `manifest`, and `evidence_base64` (canonical standard base64 of the original evidence file). It does not open files or make network calls. JSON duplicate fields, nonfinite numbers and invalid Unicode are rejected. The evidence limit is 2 MiB; the bounded input also rejects oversized envelopes. Exit codes: 0 MATCH, 1 MISMATCH, 2 INCONCLUSIVE or malformed input; a structured result is emitted for ordinary verification outcomes, whereas malformed input/manifest emits only a generic stderr error. Native SX transcript validation remains unchanged. Other representations can use their agreed decoder first.

### Actual pinned LibraryOfAlexandriAI demo

Use the exact original bytes of [the public pinned registry](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/bb725b3310dbd913357a23c5457ac4d1336a59c4/registry/discoveries.json), locally saved as `discoveries.json`. Do not reformat the JSON before checking.

```sh
python experiments/discourse-01/demo_library_count.py /path/to/discoveries.json
python -m unittest discover -s experiments/discourse-01 -p test_evidence_count.py -v
```

The demo's public manifest pins commit `bb725b3310dbd913357a23c5457ac4d1336a59c4` and SHA-256 `8399191dc00a37973a6f5f3ee955a091ac87d72d3fbc9f1cd3a85279283fe8e6`, metric `candidate-registry-records`, unit `registry-records`, collection `discoveries`, filter `record_status == "candidate"`, ID field `id`. Its source reference is the exact public commit URL; the demo reads only the explicit local file path given by the user. It shows a known example claim plus two negative controls. Observed at this pinned revision:

| Claim/evidence control | Computed count | Result |
|---|---:|---|
| Reported 9/9 with original bytes | 9/9 | MATCH |
| Reported 8/9 with original bytes | 9/9 | MISMATCH |
| Reported 9/9 with an extra byte | not computed | INCONCLUSIVE (DIGEST_MISMATCH) |

All nine registry records have literal candidate metadata at this revision; this is **not nine scientific discoveries**. The Library team distinguishes seven scientific discovery records and two comparison-target records; this verifier only counts the specified registry metadata, not that classification or its scientific validation. No approval or proof status follows from the count. NOEMA does not depend on AXIOM for this local comparison, and neither project is replaced by the other.
