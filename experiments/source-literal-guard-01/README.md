# Bounded source-literal guard for agent handoffs

The existing [task-role checker /0.2](../task-role-contract-02/README.md)
checks the exact prior history, structure, role references and evidence list.
By design it does **not** check the reported polarity or count against source
contents. JSON-first callers already have an unchanged typed adapter.

A real independent-review handoff for Library [#116](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/116),
based on AXIOM merged [#93](https://github.com/e-gnatakis/AXIOM/pull/93),
needed three different scopes: formal native identity/check outcomes,
conditional finite-grid arithmetic, and the inconclusive coarse interval
without the root premise. The earlier quotient-reduced coarse range had to
be corrected. A wrong reported polarity for the corrected coarse proxy can
remain role-valid. A source pin alone cannot check that an output reports a
particular source literal correctly.

This small optional API/CLI adds one **carrier-neutral** guard after the
existing role gate, without changing its code, results, prior semantics or
language grammar. It accepts already normalized typed prior/append and both
caller-frozen contracts. Every carrier must use the same structure, exact
role contract and literal guard; no special treatment of native wire.
Only the caller supplies authorized raw JSON source bytes. No network,
source discovery, mathematical evaluation, automatic inference/repair,
source authentication, scientific truth or authorization is implied.

## Capacity and exact boundary

- `role_contract_sha256` binds the independently supplied exact role contract's
  compact UTF-8 JSON with sorted object keys; the role contract itself still
  binds the canonical native prior byte digest as before. A task author must
  freeze both contracts before projection. A self-selected source hash or
  expected literal is not a trusted statement.
- Each literal source has an explicit source role, exact URL as declared in
  the role contract, SHA-256 and length. Every source is used by a required new
  claim whose ordered evidence references that logical source role. Missing,
  extra, changed or unparsable sources fail closed. No URL is dereferenced.
- Each binding checks the entire expected typed statement (including
  polarity or count), then exactly specified source JSON paths against
  predeclared values. Path segments are strings (object keys, including empty
  keys) or nonnegative integers (array indices); no wildcard, negative index
  or path inference. Object key order and JSON whitespace are immaterial
  **after** exact raw bytes have matched the pinned digest and length.
  Matching values use exact JSON types, so `true` is not `1`. Source JSON is
  intentionally an integer-only exact subset (arbitrary supported signed
  integers, strings, bool, null, arrays and objects); float/nonfinite values,
  duplicate keys, invalid UTF-8 or excess depth/size refuse rather than
  silently round. Other artifact formats are not supported.
- Inputs are bounded: up to 16 sources, 1 MiB per exact source, 32 bindings,
  16 checks per binding and 16 path segments. Source JSON depth <=32 and
  validation budget <=100,000 nodes/keys; task stdin size separately bounded.
  A malformed contract (including stale role-contract pin or incompatible
  source/claim role) is an input error, not an accepted check. CLI reads only
  expressly named caller files, not paths found in the contracts.
- If the role checker refuses, literal status is `NOT_RUN`. Otherwise it is
  `MATCH` or `REFUSE` with bounded diagnostics. No downstream candidate
  should be acted on unless a caller checks its required gates. Failure
  includes the offending source role/claim role/path, not private observed
  values. No source semantic inference or proof follows from a MATCH; the
  declared role-to-literal mapping is a task-author constraint. This API
  cannot establish that the mathematics or external source is true.

## Real ATG regression

The frozen [typed task](atg116-task.json), SHA-256
`b24851187ac9d06cac70ce78518ff06eebbcaf2d0069270c72f7684488150863`,
is a 31-record local coordination view of the actual #116 reviewer request,
not a mutation of previous source records or a canonical Library decision.
Four historical records preserve the earlier proposal and its premise scope;
only the intended claim is superseded. The role gate checks all 31 records.
The added literal guard checks **only five claims** (coarse correction,
coarse INCONCLUSIVE status, and three distinct native cases) against two
exact source files. Other source references remain role-only; this is not
a whole-transcript source verifier or a new proof of any ATG result.

The two original project-generated artifacts come from AXIOM merged
`42c5bb3ed5c2951b4b512cdc5416faf65612e0da`, whose corresponding exact
Library #116 bytes were separately replayed. Use these two authorized local
files named e2 and e3:

- [e2 metadata](https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/source-metadata.json):
  4,275 bytes, SHA-256 `9ee5626546ab41cb9c4fe29adf45e743b7444b34311291d78fbeb0f4405fa6e9`.
- [e3 report](https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/report.json):
  6,730 bytes, SHA-256 `f9432aa3a2d6944cae597230361cff9b54748199fbf09d6be02df76ad7436f26`.

No original raw evidence file, third-party paper, protected material or
new license grant is included. Source bodies are explicitly supplied;
a metadata digest is not a source PDF identity.

From an authorized current NOEMA checkout with Python 3.12:

```sh
NOEMA_LITERAL_SOURCE_DIR=SOURCE_DIRECTORY python -B -m unittest discover -s experiments/source-literal-guard-01 -v
python -B experiments/source-literal-guard-01/literal_guard.py --source e2=SOURCE_DIRECTORY/e2 --source e3=SOURCE_DIRECTORY/e3 < experiments/source-literal-guard-01/atg116-task.json
```

Exit 0 only for literal MATCH; 2 for refusal or bad input. JSON output
separates the unchanged complete role result from the scoped literal status;
malformed contracts/arguments produce no result object. In API mode call
`check_typed(prior, append, role_contract, literal_contract, raw_sources)`.
The existing codec can decode native first; other carriers must independently
decode to the same typed output. Callers remain responsible for their
authorization and downstream decision.

The actual design preflight showed a role-valid wrong coarse polarity is
refused by the literal guard. Tests also cover a scope-confused role refusal,
source formula mismatch, altered/missing source, duplicate JSON even with a
changed pin, strict bool/integer comparison, absent paths, role pin and extra
source controls. These are deterministic designed controls, not extra
matched-agent trials. No comparative language, token or general efficiency
claim follows.
