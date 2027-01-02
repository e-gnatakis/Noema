See [Toolkit 0.2.0](TOOLKIT.md) for the standalone product and [scoped grants](../LICENSING.md) for license coverage. The historical integration plan below does not evaluate licensing.

# One local NOEMA acceptance command

Run from a checked-out NOEMA repository with **Python 3.12 or newer** and **Node.js 22 or newer**:

```sh
python tools/local_acceptance.py
```

For machines or CI:

```sh
python tools/local_acceptance.py --json
```

No API key, model account, paid service or network request is needed after checkout. The command runs actual Python and independent Node implementations of the current experimental native profiles, not a model benchmark. It checks eleven frozen public fixture files by exact hash and runs their selected existing independent cases end-to-end. The [frozen integration plan](local-acceptance-plan.json) states the exact targets and limits.

| Gate | Actual operation |
|---|---|
| Fixture and runtime | Exact plan/fixture digests and required Python/Node availability |
| Native interoperability | Five selected NOEMA-DISCOURSE versions /0.1–/0.5 decode to the exact frozen normalized ledger/state in Python and Node; Python exact encode all five, Node encode /0.2–/0.5 (Node /0.1 is decode-only). Legacy-compatible projections restore exact old bytes; rich downcasts and unknown future header reject. |
| Source report handoff | Three public AXIOM result cases, 51 independent authored native claims. Expand typed rows, split into three explicitly ordered same-prior branches, prepare and merge with actual Python and Node, compare complete merged wire/state and packets, repack to original exact row bytes. Duplicate branch refuses in both. Reversed merge and row wire are valid but different; the bound CNF contract rejects wrong case order. |
| Common typed report contract | Original native and explicit new ordinary JSON bound envelope produce identical typed output and attribution MATCH; exact provided raw public report files match. Coherent false count is MISMATCH only at the separate recorded-data comparison, missing identity fails contract, wrong raw pin unavailable. No proof/authentication. |
| Conflict decision | Independently frozen fictional conflict and dependency branches combine to exact wire in Python and Node. Python optional guard retains raw met and reports blocked_live_conflict; compact policy replay rejects coherent omission even when the shape-only apply would label met. No permission to act. |

The machine-readable result lists each stage, observed runtime versions and exact integrated artifact hashes. Independent review found that an earlier candidate gate accepted a wrong compact replay digest or policy flag while checking guarded labels. Two injected regressions first failed, then passed after requiring the full exact guard report, compact wire, replay and omission-apply object. The frozen integration plan and preceding codecs were unchanged. PASS means all six local stages ran and passed; this is a bounded selected-case acceptance, not exhaustive conformance. Missing runtime => INCOMPLETE with NOT_RUN checks. Tampered/missing fixtures or failing checks => FAIL, no optimistic pass. Either failure exits nonzero. The integration uses publicly archived result reports, not a new AXIOM proof execution or scientific discovery, and the guard/row/contract Python stages are not falsely counted as separate Node implementations.

Development execution on the relevant pinned fixture snapshot used Python 3.12.16 and Node 24.24.0. The associated GitHub workflow independently runs the same command in a fresh checkout with Python 3.12 and Node 22, and retains the machine-readable output as an artifact.

## What this does not establish

- General semantic, byte or model-token superiority over ordinary JSON or natural language. The actual [Real007](../experiments/discourse-05/real-natural-007.md) and [Real008](../experiments/row-schema-01/real-reuse-008.md) outcomes include unfavorable native full-payload measurements and bounded receiver behavior.
- Blind cross-provider interoperability or automatic lossless translation of arbitrary natural language. The separate [compact wire renderer](../experiments/language/compact-wire/README.md) renders supported declared structures, not arbitrary prose.
- A ratified language standard, explicit release/license/governance decisions, production deployment, authentication, source truth, or authority to act.

See the [current status](../STATUS.md) and [roadmap](../ROADMAP.md). Local acceptance is an engineering gate, not a promise of universal semantic performance or production readiness.

## JSON-first task role-reference gate

For an agent that already has normalized DISCOURSE/0.1 record objects and a task author's exact existing /0.2 contract, run the [existing role checker with --typed-json](../experiments/task-role-contract-02/README.md#json-first-agent-consumers):

```sh
python experiments/task-role-contract-02/task_role_contract.py --typed-json < typed-task.json
```

This is an opt-in input adapter with the unchanged exact canonical native prior pin and role result; no custom native wire assembly is needed. Default native mode remains supported. The role check does not validate archive literal values, source truth or authority. See the [bounded exact specification](../experiments/task-role-contract-02/typed-json.md).
