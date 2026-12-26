# Bounded premise-change revalidation obligation for agent handoffs

The actual ATG / unit-distance handoff had a concrete premise-dependency error:
the earlier AXIOM draft reported a coarse range `[0,4]` after dropping
`r^2=2` and irrationality, but its code still used the quotient-reduced
expression `2+r`. The repaired merged AXIOM [#93](https://github.com/e-gnatakis/AXIOM/pull/93)
uses the unreduced squared distance `(1+r/2)^2+(r/2)^2 = 1+r+r^2/2`
when those premises are absent and reports `[1/2,5]`, INCONCLUSIVE. Neither
formal negative native witness is a refutation at an actual conjugate root.

This small optional transport **obligation guard** uses the existing
[carrier-neutral source-literal guard](../source-literal-guard-01/README.md)
and unchanged role/ledger contracts. It does not evaluate expressions,
prove implications, decide scientific truth, fetch sources, make a
canonical decision or change language/profile grammar. It checks declared
dependencies and whether an explicitly frozen new source/report linkage
matches the raw bytes and reported literals after a required premise is
removed.

## Contract scope

The caller freezes a predecessor state's canonical JSON SHA-256, next
premise list and next expression identity, exact literal-task SHA-256 and
source/report binding. The fixture's predecessor is a **local view of the
rooted expression's applicability requirement plus historical erroneous
draft artifacts**. It is not a claim that the old coarse result was
mathematically valid, an authenticated ledger, or a mutation of previous
source documents.

- A premise is an explicit unique ID with exact non-null JSON literal
  meaning. Retained IDs cannot silently change meaning. The predecessor
  expression identity includes exact UTF-8 text hash and declared required
  premise IDs. This profile concerns only a nonempty loss of a declared
  required premise; it deliberately does not cover arbitrary algebraic
  implications or reductions.
- Once a required premise is lost, the old expression identity/text hash
  cannot be reused as valid. The frozen next expression must have distinct
  ID and text hash and explicit required premise IDs all present in the
  next scope. The next premise list/digest and predecessor pin must match
  exactly (preserving the declared order; no inferred normalization).
- A candidate of state `NOT_RUN` or `BLOCKED` may retain an explicit new
  proposal or no expression, but must have **null** result and supply no
  literal task or source bytes. `BLOCKED` includes the caller's blocker
  description; `NOT_RUN` has none. Such a valid transition is `OPEN`, not
  a cleared revalidation. A prior/invalidated expression is not accepted
  even as the proposed new one.
- `REVALIDATED` requires the exact new expression, a report pin and
  metadata pin different from the historical artifact pins, exact literal
  task digest and the source role/metadata/report relationships. The
  literal task must explicitly check the new expression text, omitted
  premise values, added premise values, report-to-metadata pin,
  reported outcome and caller-declared result paths against the supplied
  raw bytes; the actual reused literal guard and role gate are recomputed
  (no caller-supplied MATCH accepted). A success is
  `REVALIDATED_REPORTED`: **the declared transition and newly pinned
  reported evidence agree**. Even INCONCLUSIVE is a legitimate reported
  outcome. No mathematical validity follows.
- Any purported truth, authorization or canonical-promotion claim is
  refused; output authority flags always false. A malformed contract
  raises an input error; semantic mismatch gives an explicit REFUSE.
  Independently frozen caller contracts are the trust boundary; a
  caller-rewritten expected digest/role contract is not authentication.
  No raw source identity/authorization is inferred from hashes.

The accepted scope is intentionally narrow. Expression identities are
exact bound text and hash, not an AST prover. Declared required premises
are dependencies supplied by the independent task author, not inferred
logical necessities. Future reuse of the same expression under changed
premises would need a separate explicit revalidation contract; this
profile only covers the present invalidation-with-replacement case.

## Actual old and repaired source artifacts

Use four explicit authorized project-produced source JSON files:
- [old_e2 / historical metadata](https://github.com/e-gnatakis/AXIOM/blob/94daee1339ba40c5bd40f8f3d53e334efba13f6d/research/atg-unit-distance-bridge/source-metadata.json),
  3,956 bytes SHA-256 `0b55a4cd7f4312c5b7680a6c225b0b52e1884e05e9cc2eee3c644ac5682ab423`.
- [old_e3 / historical report](https://github.com/e-gnatakis/AXIOM/blob/94daee1339ba40c5bd40f8f3d53e334efba13f6d/research/atg-unit-distance-bridge/report.json),
  6,559 bytes SHA-256 `6348a01b6be1a9a6d8a8b724aadd41f2fcb0a986898f39bb88092b24d5292664`.
  The [old draft replay source](https://github.com/e-gnatakis/AXIOM/blob/94daee1339ba40c5bd40f8f3d53e334efba13f6d/research/atg-unit-distance-bridge/replay.py)
  SHA-256 `9d2344eb24e99dc57fa21c1f43b5af99f38fae034524b8876731b69cbc0cd4e9`
  was inspected as historical provenance; this guard does not execute it.
- [e2 / repaired merged metadata](https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/source-metadata.json),
  4,275 bytes SHA-256 `9ee5626546ab41cb9c4fe29adf45e743b7444b34311291d78fbeb0f4405fa6e9`.
- [e3 / repaired merged report](https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/report.json),
  6,730 bytes SHA-256 `f9432aa3a2d6944cae597230361cff9b54748199fbf09d6be02df76ad7436f26`.

The [small transition fixture](atg93-transition.json), SHA-256
`4496034f5d0250b0b990a9dfa3a930edf0c18cc3e464c6f6a53aba1745fee4bc`,
reuses the existing exact frozen [#99 typed task](../source-literal-guard-01/atg116-task.json)
without duplication, adding just two explicit checks: bounded r interval and
the report's exact source metadata SHA. The derived literal task is itself
pinned in the transition contract. The original task and existing guard
remain unchanged. No raw third-party paper, original raw evidence file,
or new rights grant is included; the new artifacts remain outside the
existing limited license grant.

From an authorized current NOEMA checkout:

```sh
NOEMA_PREMISE_SOURCE_DIR=SOURCE_DIRECTORY python -B -m unittest discover -s experiments/premise-revalidation-01 -v
python -B experiments/premise-revalidation-01/demo_task.py | python -B experiments/premise-revalidation-01/premise_revalidation.py --source e2=SOURCE_DIRECTORY/e2 --source e3=SOURCE_DIRECTORY/e3
```

Only actual current repaired e2/e3 bytes are needed by the guard; the two
historical artifacts are read/pin-checked by tests and used as stale
negative controls. CLI accepts the explicit prior/proposal/contract/literal
task JSON and only expressly named local source paths. Exit 0 means
REVALIDATED_REPORTED, 3 means OPEN (obligation not cleared), 2 means refusal
or malformed input. API: `check_transition(prior, proposal, contract,
literal_task, raw_sources)`. Open transitions require `literal_task=None`
and an empty raw-source map. No network or tool invocation occurs in the
guard itself.

The real old and repaired artifacts are used in tests; negative cases are
designed controls, not additional actual matched-agent trials. This is a
bounded transport-infrastructure capability and does not establish a general
NOEMA language advantage.
