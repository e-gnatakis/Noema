# Explicit correction targeting /0.2

Imagine two earlier reports from the same attributed speaker concern the same assertion but cite different sources. You ask an agent to correct **only the first report**. The unchanged ledger grammar can accept corrections of either report if they meet its signature, scope, actor and active-state rules. Yet correcting the second report changes which report stays active. Valid syntax is not sufficient task fidelity.

This optional contract checks the exact task against a prior transcript. It extends [task roles /0.1](../task-role-contract-01/README.md) with two bounded role types: an explicitly designated prior claim and a new correction with exact old/new/evidence references. It binds prior and fresh logical roles by independent selectors before checking references. An intentionally crossed correction target can therefore be structurally valid but get a `REFERENCE_MISMATCH` for field `old`.

No existing grammar, `/0.1` contract or codec changes. No external model, claim truth, authorization, automatic inference or repair; no claimed improvement in bytes, tokens or all-purpose communication. The independent authoring and [specification](SPECIFICATION.md) describe the exact bounded test. Repeated same-actor new corrections are ambiguous and refused, rather than solved by selecting the reference combination that looks best. The source history and prior raw digest bind task context, not source authenticity.

Run the checker and old compatibility controls locally, with Python 3.12+:

```sh
python -m unittest discover -s experiments/task-role-contract-02 -v
python -m unittest discover -s experiments/task-role-contract-01 -v
```

The CLI takes one JSON object with `prior`, `append`, and `contract`, and returns an exact structured result. Exit 0 is task-contract match; 2 is refusal. Every failure has no partial role bindings. Structural validity, task compliance, source truth and authorization remain explicitly separate.

## JSON-first agent consumers

The existing experimental checker now has an opt-in transport adapter. If an agent already holds the existing normalized DISCOURSE/0.1 JSON object and ordered append records, it need not construct native strings, split a full encoded transcript, or use the task-specific archive experiment. Default native input remains unchanged.

```sh
python experiments/task-role-contract-02/task_role_contract.py --typed-json < typed-task.json
```

The same JSON envelope has three keys: **prior** — the existing normalized object (profile, context, participants, records); **append** — ordered list of existing normalized record objects; **contract** — the unchanged NOEMA-TASK-ROLE-CONTRACT/0.2 object. The caller-supplied prior_sha256 must still bind the exact canonical native prior UTF-8 bytes from the existing encoder. This is not a hash of the JSON text; the adapter never silently creates/replaces the pin. A valid canonical prior with stale pin fails before append validation. An unencodable typed prior produces structural-invalid with unknown pin status; an invalid append after the matched prior produces structural-invalid with pin matched. A successful check returns the same role result, not a proof or authority.

For a concrete independently frozen input based on the actual AnTT archive task's **role substage**:

```sh
python - <<'PY' | python experiments/task-role-contract-02/task_role_contract.py --typed-json
import json
from pathlib import Path
f = json.loads(Path("experiments/task-role-contract-02/typed-author-cases.json").read_bytes())
print(json.dumps(next(c["input"] for c in f["cases"] if c["name"] == "baseline")))
PY
```

Python agents can also call `check_typed_append(prior, append, contract)` directly in this module. The adapter exposes the existing exact role gate only; for example, a role-valid wrong archived polarity remains role-valid here and requires an independent archive check as in [handoff 016](../antt-archive-handoff-016/README.md). Arbitrary natural prose, unknown versions and automatic downgrade are not accepted. The [exact adapter specification](typed-json.md) is unchanged after freeze.

The independent typed fixture was frozen before code reveal (SHA-256 `8bcb220d8c8afca6216bc6edde9b231100b202db0f23e317378940a947f58396`). Spec commit `05f598229afcd58ebdc14d2b9cb6b7d2a34d2651`, implementation freeze `418d373e2c5c109b5f2d250b0e9001c37f1eeff5`, unchanged fixture commit `812a04072d18f012adb582873395508cec5f54a7`. All 30 independently authored exact API cases and 32 actual CLI invocations (same 30 plus 2 duplicate-key controls) matched: 5 accepted, 5 role refusals, 2 stale canonical prior, 8 invalid typed prior (unknown binding), 9 invalid append (matched binding), 1 malformed-contract exception. All 58 structurally representable prior native fixture cases and all 15 actual archive role-substage cases match the original gate result. Native default and equivalent typed CLI produce byte-identical result text in paired accepted and crossed-target controls. This is practical one-invocation input convenience and backward-compatible validation, not a new language feature or general efficiency win.

## Independently frozen evidence

The specification was frozen at commit `883db413e9826fb9bdc25dc1fced33025df022a3` (SHA-256 `2653bdabca5477f5cc993311f813a456901d19ff75eedd72ab46faff2c42248e`). The dedicated linguist independently authored 23 exact [fixture cases](author-cases.json), frozen before candidate code was uploaded (fixture commit `61cbe3b4e33ca2ac7ac33bc222353f73042b907a`; SHA-256 `fa7411b34154f98cc8d0aa6489a4edac31178c67bbb04b0dad870a2d77673c5c`). This is a deliberately synthetic correction task with reserved example.org URLs, not a real scientific correction. The case expectations derive from the frozen spec, not from checker output.

All 23 exact results passed: 2 accepts, 8 structurally valid task refusals, 1 stale prior pin, 5 structural refusals, 7 malformed contracts. Every case was also executed through the actual CLI. The unchanged grammar marks `c1` superseded on the intended append and `c2` superseded on the crossed append; /0.2 matches only the intended append. The /0.1 checker cannot express the complete task. All 50 previously frozen /0.1 outcomes reproduced under the new version, with the original profile kept unchanged.
