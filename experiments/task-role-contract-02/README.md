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

## Independently frozen evidence

The specification was frozen at commit `883db413e9826fb9bdc25dc1fced33025df022a3` (SHA-256 `2653bdabca5477f5cc993311f813a456901d19ff75eedd72ab46faff2c42248e`). The dedicated linguist independently authored 23 exact [fixture cases](author-cases.json), frozen before candidate code was uploaded (fixture commit `61cbe3b4e33ca2ac7ac33bc222353f73042b907a`; SHA-256 `fa7411b34154f98cc8d0aa6489a4edac31178c67bbb04b0dad870a2d77673c5c`). This is a deliberately synthetic correction task with reserved example.org URLs, not a real scientific correction. The case expectations derive from the frozen spec, not from checker output.

All 23 exact results passed: 2 accepts, 8 structurally valid task refusals, 1 stale prior pin, 5 structural refusals, 7 malformed contracts. Every case was also executed through the actual CLI. The unchanged grammar marks `c1` superseded on the intended append and `c2` superseded on the crossed append; /0.2 matches only the intended append. The /0.1 checker cannot express the complete task. All 50 previously frozen /0.1 outcomes reproduced under the new version, with the original profile kept unchanged.
