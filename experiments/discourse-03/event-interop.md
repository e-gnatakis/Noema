# JavaScript occurrence/observation discourse conformance

The independently implemented JavaScript /0.3 codec extends the prior native JS parser/state reducer with separately typed occurrence and observation-act forms, exact explicit prior event/observation scope references, an observer distinct from the transmitting speaker and attributed actor, and type-specific signature, polarity, conflict/correction and stale question semantics from the [written specification](SPECIFICATION.md). Existing Python and JavaScript /0.1 and /0.2 codec files remain unchanged. The new implementation carries forward exact BigInt quantity arithmetic; it does not add recursive causality, infer event truth from an observation, identify an event across descriptions, or authorize actions.

The JavaScript implementation decodes exact canonical native SX, derives the ledger state and encodes exact normalized values back to canonical SX. Explicit `project02` rejects any occurrence/observation statement or query anywhere in history; otherwise it substitutes only the header, validates with the unchanged separate JS /0.2 parser and compares all normalized records and state except profile identifier. Explicit `project01` then invokes that prior profile's own legacy-only projection, rejecting quantities everywhere in history. No unsupported statement is lowered to opaque fact/quantity or approximate value.

## Frozen and additional comparisons

The original 48 independently authored and boundary cases remain unchanged (SHA-256 `e10d9f632340000f86ce4372a8f28e540e2bba39a6a0fe7ef9918d66af186128`); the separately retained original author states and two-state-label clarification occurred before Python implementation, not after either implementation. Before JS implementation, full exact Python normalized/state outputs from merged reference `5ea85faa7f9871a28dd31ad1bb77f45bcce05fc0` were frozen separately, SHA-256 `9ba36de5a07799b9c6cce2f7287c0ac451e875e8c33d5f4a5b7010c24886e6b3`, commit `fe7df1213b7c7dfe88c673916d9d8048cc89f15c`. This is a reference comparison, not new independent semantic gold.

Observed independent JS results:

- **48/48** frozen new expected labels, statements/queries/state and full exact Python reference outputs (12 accepted with byte-identical encoder roundtrips, 36 rejected).
- **44/44** prior quantity cases under explicit /0.3 legacy-only header (14 exact normalized/state and original /0.2 projection, 30 rejected); **63/63** prior /0.1 discourse cases (19 exact original bytes through explicit chained projection, 44 rejected).
- **200/200** additional deterministic postfreeze differential comparisons (100 valid exact observation history/renewal cases and 100 invalid signature/actor mutations), plus direct checks of observation denial nonimplication, explicit scope/role boundaries, stale answers, inactive unsupported projection, mixed quantity state, malformed normalized fields and CLI input limits.

These are language codec/state conformance checks, not independently authenticated model identities or evidence of improved general semantic reasoning or scientific truth.

## Run locally

Requires Node.js 22, Python 3.12 for reference/differential tests only. Runtime uses local standard libraries and the existing pure JS profile/helpers; no model, external package or network call.

```sh
python experiments/discourse-03/freeze_js_event_reference.py | cmp - experiments/discourse-03/event-js-reference.json
node --test experiments/discourse-03/test_event_decoder.mjs
node experiments/discourse-03/event_decoder.mjs both <<'SX'
(hello NOEMA-DISCOURSE/0.3 demo a b)
(scope s1 b report statement-context)
(scope s2 b event occurrence-scope)
(scope s3 b observation observation-scope)
(source e1 b https://example.org/report)
(claim c1 b Team reported s1 certain (occurrence (event changed sample s2) affirm) (evidence e1))
(claim c2 b Team reported s1 certain (observation Lab s3 (event changed sample s2) deny) (evidence e1))
SX
```

Commands `decode`, `check`, `both`, `encode`, `project02`, `project01` mirror the Python profile CLI. Exit 0 successful designated operation, 2 malformed/incompatible. Library decoding accepts exact canonical frames and no trailing LF; CLI strips at most one final LF as transport. Encoding uses a bounded strict JSON envelope and rejects duplicates, invalid Unicode, unsafe integers, non-integer numeric tokens, depth overflow, malformed/incompatible typed fields and unsupported down-projection.

### Actual public source-report check

Use original bytes of the [pinned public Palmer packet](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/examples/research_packets/palmer.json):

```sh
node experiments/discourse-03/demo_palmer_occurrence.mjs /path/to/palmer.json
```

The independent JS demo checks the pinned digest and literal source status `MATCHES_PINNED_RESULT`, emits the exact same normalized attributed **reported occurrence** and state as the Python demo. The packet's raw measurement replication, AXIOM replay, scientific truth and canonical promotion flags remain false. Both demos separately report no independent calculation by NOEMA, no authenticated observation, no scientific truth and no authority. The observation-act examples are fictional; the real packet does not supply an authenticated observer. The demo reads only an explicitly supplied regular local file, not any received source URL.
