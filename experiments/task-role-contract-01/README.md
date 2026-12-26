# Explicit source-role task checking /0.1

A valid transcript can still connect the wrong claim to an existing source. In the actual public-source example below, two reports concern positive and negative Pearson-sign checks; both sources exist, so simply validating the old discourse grammar cannot differentiate a correctly attributed pair from a pair with crossed evidence references.

The existing [task contract /0.2](../discourse-01/task-contract.md) cannot declare two source or two claim roles: its validator allows one rule per record kind. It rejects the complete two-source task as unsupported. Forcing a single-source rule refuses even the correct pair because of cardinality; it is not a solution. The new **optional role contract** uses the unchanged discourse /0.1 grammar and explicitly names each required source, scope and claim role. Fresh transcript IDs can change without altering the task meaning.

## Actual bounded example

The independent author selected two actual public [AXIOM sign-check reports](https://github.com/e-gnatakis/AXIOM/tree/f1cb8f3c49a111b9a2a037c9af8c3fca1598ef1e/examples/pearson-normal-rounding) from the selected exact synthetic Pearson scope. The known prior evidence document and positive case scope are pinned; the append must declare a negative case scope and two distinct source URLs. Each case-specific report claim must reference the correct scope and the ordered evidence list **prior common document, own new report**.

| Candidate | Discourse grammar | Role contract |
|---|---|---|
| Correct two claims, two sources and scope/evidence bindings | Valid | Match |
| Same content with the two own-report references crossed | Valid | Refused: two REFERENCE_MISMATCH errors |
| Both case scopes crossed | Valid | Refused |
| Fresh IDs and independently legitimate declaration order | Valid | Match |
| Prior pin stale or ambiguous duplicate claim anchor | Not evaluated / valid as appropriate | Refused |

The report predicate and subject are task-requested literal shape, not an expected truth or numeric gold value. A changed reported polarity/count still satisfies the same shape/reference contract if everything else matches. The checker deliberately does not establish mathematical proof, source authenticity, computed counts or authorization. The actual independent formal verification of these sign reports remains a separate AXIOM result; the role checker does not run it or fetch URLs.

## Try it locally

From the repository root, requires Python 3.12+ standard library:

```sh
python -m unittest discover -s experiments/task-role-contract-01 -v
```

Run the frozen example through the actual CLI:

```sh
python - <<'PY' | python experiments/task-role-contract-01/task_role_contract.py
import json
from pathlib import Path
f = json.loads(Path("experiments/task-role-contract-01/author-cases.json").read_bytes())
print(json.dumps(next(c["input"] for c in f["cases"] if c["name"] == "baseline")))
PY
```

Replace `baseline` with `crossed_evidence_both_claims` to see exact task-role feedback and exit 2 despite structural validity. Success returns the resolved prior/fresh role IDs; any refusal returns no partial binding. Source and scope roles are matched by exact task anchors, claim roles by explicit attributed actor, mode, certainty and statement shape. References are checked **after** matching, not used to select whichever role makes a response appear correct. Ambiguous overlapping roles, extra records, wrong prior ID and stale exact prior digest refuse rather than guess. The old /0.2 contract and every codec remain unchanged.

## Independent acceptance

The written [specification](SPECIFICATION.md) predates the independent linguist's [fixture](author-cases.json) and [author note](author-note.txt), and both predate implementation. All 50 frozen expectations pass: 6 exact successes, 24 structurally valid contract refusals, 8 structural refusals, 2 stale prior-pin refusals and 10 malformed-contract errors. Exact CLI success/refusal/malformed checks pass as well. This is a bounded role-reference checker for scope/source/claim on DISCOURSE/0.1, not a general graph solver, arbitrary task planner, translation model, scientific oracle or authority mechanism. No model was invoked and no token-efficiency/general superiority claim is made.
