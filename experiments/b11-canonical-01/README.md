# Finite B11 canonical source-case checkpoint (proposed /0.1)

A local executable semantic validator for the **specific eight-turn synthetic B11 source case**, distinct from the still-unmerged historical #26/#29 contract proposals. It checks explicit canonical records against an independently authored, reviewed source-case proposal; it never judges underlying telemetry or general language understanding.

- [Discrepancies and source pins](DISCREPANCIES.md) record 16 explicit decisions and the nine actual historical schema diagnostics; [proposed contract](PROPOSED-CHECKPOINT.md) defines the one finite checkpoint authority, not a ratification of v0.3.2.
- An independent grammar/source reviewer identified before authoring that recorded-in Run 2 alone does not capture C's reported **recording scope restricted to Run 2**. The revision distinguishes that statement from claiming no actual reduction occurred elsewhere. [Independent review notes](author-review.md) and original proposal commits preserve that finding. The four unresolved alternatives remain explicit.
- The [independent author fixture](author-canonical-case.json) was frozen at commit `34b01d313ab5b92edbe4cdca276a3fd10b1b76f9`, SHA-256 `c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043`, containing 37 objects, 38 facts, 37 object origins, 8 nested readings across four unresolved sets. No runtime output was fed into the independent author.
- The [mutation inventory](mutation-inventory.json), frozen before code at `b9e9fad520ef75c7601bb796d8e54f360b6f3c0f`, SHA-256 `a463a5b5f5d5986765409cf677e3b79710f46178a87626d7890ba403fe8c600e`, provides 172 exact input SHA-256 and expected-stage controls. Two positive controls (including reordered unordered sets) passed; all 170 negatives rejected with declared failing stage. Negative categories: positive completeness 114 (all 112 single required-record omissions and two extras); structural 16; roles 13; typed references 10; identity 8; current-use 7; source origins 2.

## Try it locally

Standard-library Python.

```sh
python experiments/b11-canonical-01/checkpoint_cli.py check < experiments/b11-canonical-01/author-canonical-case.json
python experiments/b11-canonical-01/freeze_mutations.py | cmp - experiments/b11-canonical-01/mutation-inventory.json
python -m unittest discover -s experiments/b11-canonical-01 -v
```

The check reports structural, identity, typed-reference, positive-completeness, role, source-origin and explicit current-use stages independently. In the accepted example, A's current-use version is claim_1 through turn 3 and claim_2 from turn 4; claim_1 remains in historical retention. No proposal automatically adopts a replacement. All four alternative sets are unresolved. The result says `carrier_trace: NOT_EVALUATED` because no candidate carrier is inspected; `authorization_established: false`. Missing a required positive fact fails even if the finite explicit forbidden-predicate count is zero. That count is only syntax, not general semantic non-entailment.

The initial local implementation run rejected the two positive cases and produced 156 overall expectation mismatches, because an ID regex omitted the dot in the two explicitly declared annotation IDs. The regex was corrected to admit those source IDs; independent author and mutation inventory bytes were unchanged. The fixed run passed all 172 frozen controls and 8 test groups, including exact raw author fixture, canonical set permutations and pin failure. This was an implementation defect, not a historical schema or author-gold edit.

Historical schema diagnostics can be reproduced without accepting that schema as authority (optional installed `jsonschema`, no automatic download):
```sh
git show 3af0c188497190302f3ef152659af929a63970a4:experiments/validation/schemas/b11-projected-fact-set-v0.1.schema.json > /tmp/b11-historical-schema.json
python experiments/b11-canonical-01/probe_historical_schema.py /tmp/b11-historical-schema.json | cmp - experiments/b11-canonical-01/historical-schema-probes.json
```
The historical branch commit must already be available locally; the script requires its exact schema digest.

## Not yet established

This checkpoint does **not** implement total Candidate A/B/C carrier projections, verify their candidate-local traces, compare model/provider reconstructions, interpret arbitrary discourse, rank encodings, ratify B11, or prove a scientific/operational claim. The previous draft PRs remain unchanged and open; this separate checkpoint explicitly includes reviewed source-backed additions (rather than claiming conformance to those drafts). The next distinct milestone is actual candidate-carrier mappings with trace validation, beginning with a closed schema and independently authored migrated carrier.