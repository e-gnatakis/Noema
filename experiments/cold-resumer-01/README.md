# Cold-resumer receiver-current acceptance (isolated experiment)

A historically consistent receipt does not establish that the receiver's
current revision is still the predecessor on which it was requested. The
existing [premise revalidation guard](../premise-revalidation-01/README.md)
checks the independently frozen prior state, premises, expression and report
linkage supplied by the caller. The role and source-literal guards likewise
check their supplied transcript, role and source contracts. They deliberately
do not persist a destination state or decide permission.

This experiment tests a small **receiver-local integration boundary**, not a
production bug, production transaction API, new protocol grammar, router
extension or registry write. An embedding receiver owns the current state,
authorization and persistence. The helper is an isolated in-memory model
with a lock and one state replacement; it is not a durable multi-process
transaction or a signature. The deterministic schedule is interleaved but
does not claim a concurrency stress test.

## Exact public evidence

A is the existing [actual ATG premise revalidation](../premise-revalidation-01/atg93-transition.json)
composed by its unchanged demo. A1 is that exact public fixture. A2 is a
**designed competing successor control** frozen before delivery: different
next-state identifier and appended claim ID with the corresponding corrected
reference, exact updated task pin, same historical predecessor and original
repaired evidence bytes. They are distinct historically valid receipts,
not distinct mathematical results. Both return REVALIDATED_REPORTED; the
reported source outcome may still be INCONCLUSIVE. B is a separate scoped
actual native residual identity check using the existing source-literal
fixture's exact claim and source. B is not dependent on A's coarse premise.

Use only the original public project-generated AXIOM merged
`42c5bb3ed5c2951b4b512cdc5416faf65612e0da` evidence:
[e2 metadata](https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/source-metadata.json)
and [e3 report](https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/report.json).
Both raw pins are checked against the existing exact fixture. No private
research or third-party source body is included. No new license grant.

## Receiver boundary and comparison

The test receiver seeds known separate A/B authoritative head digests.
It independently freezes each request ID, claim key, expected head and
normalized task digest. A request fingerprint includes the exact normalized
task, metadata and role-keyed raw source byte digests/lengths. It accepts
only an independently frozen request and a fresh recomputation of the
unchanged evidence checker. The guarded receiver checks the **current**
claim head, and atomically records its successor, append-only history and
accepted-request fingerprint under one lock. Exact duplicate acceptance
returns DUPLICATE_NOOP without a write; reusing an accepted request ID with
different content or bytes refuses. An unknown head is not implicitly
initialized. A stale sender cannot rebase its frozen request just by
substituting a newer expected head.

Designed schedule and observed guarded outcomes:

| Case | Outcome |
| --- | --- |
| Wrong evidence at current A head | EVIDENCE_REFUSE |
| OPEN at current A head | OPEN_NONPROMOTING |
| Fresh A1 | LOCAL_RECORDED |
| Independent B | LOCAL_RECORDED |
| Distinct delayed A2 valid against historical prior | STALE_HEAD_REFUSE |
| Exact duplicate A1 | DUPLICATE_NOOP |
| Same ID, different content | ID_REUSE_REFUSE |
| Unknown claim head | UNKNOWN_HEAD |

The unconditional historical-check control keeps the same frozen requests
and evidence checker but omits current-head and duplicate checks. In the
isolated schedule, it records stale A2 and records duplicate A1 again.

The existing DISCOURSE/0.1 native record codec and a test-only positional
JSON record representation reconstruct the exact same normalized typed
task. The outer frozen request and source/literal/premise contracts are
identical. Both pass through the same structural and evidence checkers;
the positional representation is not a production codec. OPEN has no
literal task to encode. There is no model trial, provider/token measurement,
full-transcript efficiency claim or matched-agent benchmark.

Actual local preflight **per carrier**, with the same eight-case schedule:

| Receiver | Historical evidence calls | Local history writes | Wrong advances |
| --- | ---: | ---: | ---: |
| Historical-check control | 6 | 4 | 2 |
| Current-head + idempotence | 4 | 2 | 0 |

Results, preserved history and final heads are identical between the two
carriers for each receiver. The benefit in this deterministic control is
the destination transaction, not the native carrier. No inference of
mathematical truth, authority, scientific/canonical promotion or production
safety follows from a local recorded status.

Run from the repository root with exact authorized project evidence files:

```sh
NOEMA_COLD_RESUMER_SOURCE_DIR=SOURCE_DIRECTORY python -B -m unittest discover -s experiments/cold-resumer-01 -v
```

The existing gate suites remain unchanged and run separately in this
experiment's workflow. The new tests also try an altered-byte duplicate
and a stale frozen request with a substituted current head.
