# Explicit task-contract checking and repair

A valid NOEMA-DISCOURSE transcript can contain a wrong task-specific term. The independent [quality diagnostic](quality-actual-001.md) demonstrated exactly that: a structurally valid response used an incorrect dependency target, then propagated it into later history despite a correct new append.

The **NOEMA-TASK-CONTRACT/0.2** checker is a separate, bounded task-level layer. It does not modify the discourse codec, source evidence, or original candidate. A caller supplies the requested append constraints alongside the exact prior transcript and proposed append. The checker first validates the combined discourse transcript, then checks the explicit task contract. Its result has separate `structural_valid`, `contract_valid`, `truth_verified` and `authorization_established` fields. The latter two are always false. A contract match does not establish accuracy of computed counts, source authenticity, claim truth, scientific verification, authorization or release readiness.

## Contract shape and limits

A contract has exact root fields `profile`, `speaker`, `records`. `profile` is NOEMA-TASK-CONTRACT/0.2. Each rule has `type`, `equals`, `refs`. One record of each declared type is required; repeated/missing kinds and extra kinds fail. The speaker must match. `equals` constrains explicit values such as scope, attributed actor, source URL, mode, certainty, query kind/metric/unit, reason, target and condition. A statement selector may specify shape but cannot require computed numeric or truth/polarity values. `refs` binds a named reference field to the unique generated record of a declared kind (e.g. dependency prerequisite → open), allowing arbitrary fresh record IDs. An evidence-role selector can require exactly the one newly emitted source role. References must satisfy the discourse ledger and permitted rule kinds. Malformed enums, impossible dependency-kind selectors and duplicate JSON object keys fail closed before or during validation. No source URL is opened.

The current restriction to one rule per record kind means this is not a full arbitrary-task specification engine: multiple same-kind claims/sources, combined prior+new evidence lists or arbitrary role graphs need a future version. It is not a general satisfiability solver. A caller must derive the contract from explicit task instructions and known evidence availability, not from hidden expected answers. An allowed claim about a count is a shape/metadata constraint; the checker deliberately does not know the correct count. This division makes feedback inspectable and useful without masquerading as a scientific oracle.

The subsequent [bounded task role-reference contract /0.1](../task-role-contract-01/README.md) addresses repeated scope/source/claim roles, exact prior digest and prior+new ordered evidence on the existing discourse grammar. It refuses overlapping independent anchors rather than solving arbitrary graphs; this original /0.2 checker remains unchanged.

## Run a fictional example

```sh
python experiments/discourse-01/task_contract.py < experiments/discourse-01/examples/task-contract-invalid.json
python experiments/discourse-01/task_contract.py < experiments/discourse-01/examples/task-contract-valid.json
python -m unittest discover -s experiments/discourse-01 -p test_task_contract.py -v
```

The first example returns a neutral `FIELD_MISMATCH` with expected and observed explicit target values (exit 2; structural validity remains true). The second changes only that field and satisfies the task contract (exit 0; truth/authority remain false). Malformed JSON or contract exits 2 without a success object. Native SX is the validation input; other representations may be normalized through their explicitly agreed decoder. Do not silently drop unsupported records or choose a replacement ID.

## Actual bounded counterfactual repair trial

An independent internal contract author saw only the task instructions and assigned evidence availability, not the actual receiver output or gold. They derived speaker, exact input-bound source, query and required dependency target/reference, without numeric values. The observed structurally valid but wrong prior response failed that contract. A new experiment took the same observed corruption and rendered it in three matched grammars, with identical representation-neutral feedback from the checker. Three fresh context-isolated internal receivers were asked to correct **only the explicitly flagged target** while preserving all identifiers and other fields. All attempts were retained; this was not a retest of the original primary quality result and no original transcript was rewritten.

| Representation | Exact single-field repairs | Prompt bytes | Reply bytes | Total application bytes |
|---|---:|---:|---:|---:|
| SX | 1/1 | 1,187 | 258 | 1,445 |
| Positional JSON | 1/1 | 1,245 | 296 | 1,541 |
| Controlled English | 1/1 | 1,274 | 285 | 1,559 |

All three repaired exactly and the explicit contract accepted each; truth and authorization remained false. Feedback supplied the required replacement literally, so this is evidence of simple feedback-driven correction, not an independent semantic quality victory or unique NOEMA benefit. All costs are actual recorded application prompt/reply bytes including feedback; provider wrappers, token usage, tool bytes, latency and independent model identity are not measured. The original quality score remains 7/9 cumulative exact and 5/6 complete chains.

The private preregistered repair freeze (SHA-256 `04320053f84faff2e10dd8e615da625f665b4abc920e985f2afa9eeea3bf5699`) used the earlier frozen v0.1 checker. An independent verifier checked eight embedded source hashes, all three exact regenerated prompt hashes, and byte-identical reproduced score from the durable actual replies. The public v0.2 checker adds stricter malformed-config checks and evidence-role relationships after review; the frozen historical source/score were not changed. Rechecking the original corrupted candidate and all three actual repairs under v0.2 reproduced the same neutral feedback and pass/fail results. Public examples and tests use unrelated fictional records, not private internal replies.

**Follow-up:** see [the adversarial evidence reconstruction diagnostic](task-contract-adversarial-001.md), where the checker detects three explicit violations but correctly does not assert numerical truth. A separate source inspection repairs a false observation in all three representations. No broader language superiority or semantic truth claim follows from either bounded trial.
