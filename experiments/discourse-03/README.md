# Occurrence and observation act — experimental NOEMA-DISCOURSE/0.3

This separate profile adds a minimal typed distinction motivated by Run 002: a report that an event occurred is not the same as a report that a particular observer performed an observation act about an event description. Denial of the reported observation act does not entail denial of the event. The event description has no persistent occurrence identity. No observation truth, observer identity, causal link, arbitrary recursive proposition or authority is inferred.

See the [preimplementation specification](SPECIFICATION.md) for exact wire/normalized fields, required prior event/observation scope references, observer versus attributed actor and transmitting speaker, typed conflict/correction signatures and explicit question resolution. The existing /0.1 and /0.2 grammar, code and canonical bytes remain unchanged.

## Try it locally

Python 3.12 or Node.js 22; standard runtime libraries only. A separate [independent JavaScript codec](event-interop.md) supports the same bounded profile.

```sh
python experiments/discourse-03/event_cli.py both <<'SX'
(hello NOEMA-DISCOURSE/0.3 demo a b)
(scope s1 b report statement-context)
(scope s2 b event occurrence-scope)
(scope s3 b observation observation-scope)
(source e1 b https://example.org/report)
(claim c1 b Team reported s1 certain (occurrence (event changed sample s2) affirm) (evidence e1))
(claim c2 b Team reported s1 certain (observation Lab s3 (event changed sample s2) deny) (evidence e1))
(open q1 a s1 (observation Lab s3 (event changed sample s2)) unknown_evidence)
(answer a1 b q1 c2)
SX
```

The two different kinds have independent reported polarity and scope. No conflict or inference from observation to event is fabricated. A denied observation-act report can explicitly answer the recorded observation question, without establishing that the act or occurrence is real.

Commands `decode`, `check`, `both` output normalized records and/or state, `encode` takes exact normalized /0.3 JSON and emits canonical SX. `project02` requires no occurrence/observation statement or query anywhere in history and exact normalized record/state correspondence after the header-version change; `project01` additionally rejects quantity statements or queries. CLI exit 0 means the designated operation succeeded; 2 malformed/incompatible. Canonical library decoding rejects terminal LF; the CLI removes at most one final LF as transport. Neither version down-projects unsupported constructs to opaque facts or quantities.

## Actual authored public packet occurrence report

Use the original bytes of the [pinned public Palmer packet](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/examples/research_packets/palmer.json):

```sh
python experiments/discourse-03/demo_palmer_occurrence.py /path/to/palmer.json
```

The demo verifies the exact packet digest and the source-reported local descriptive calculation status `MATCHES_PINNED_RESULT`, then preserves the source's bounded **reported occurrence** in native and normalized form. The source packet records a local descriptive recomputation status; the NOEMA demo does not perform that calculation or an independent AXIOM replay. It does not invent an authenticated observer. The source's raw measurement replication, AXIOM replay, scientific truth and canonical promotion flags remain false; the verifier reports independent calculation, observation authentication, scientific truth and authority false. Fictional observation-act cases do not assert anything about a real source observer.

## Frozen conformance

The spec was committed before independent authoring. A separate grammar-only internal author (written contract and prior linked grammar only, no runtime/test code) produced 24 cases with 8 valid exact expected new statements, queries and state, and 16 rejects. Two state labels in the original author expectation were clarified by that author from written legacy vocabulary **before any implementation** (conflict `active` → `live`, open `open` → `unresolved`); the original and separate clarification are both retained. No transcript or other expected semantic field changed, and this was not a trial response repair. A further 24 explicit boundary cases were independently specified before code.

The combined 48-case fixture was frozen before implementation, SHA-256 `e10d9f632340000f86ce4372a8f28e540e2bba39a6a0fe7ef9918d66af186128`. All 48 expected labels/new normalized statements and queries/ledger states match this Python implementation: 12 accepted exact native roundtrips and 36 rejected. The original 44 /0.2 quantity cases and 63 /0.1 legacy cases also agreed when tested with the /0.3 header: 14 /0.2 and 19 /0.1 valid cases explicitly projected back to exact earlier bytes and normalized state (apart from the header profile); 30 and 44 invalid cases respectively rejected. Additional tests cover mixed quantity/count/occurrence state, observer/actor/scope boundaries, denied observation nonimplication, stale answer explicit renewal, historical unsupported projection, wrong normalized fields and malformed CLI input.

```sh
python experiments/discourse-03/freeze_event_vectors.py | cmp - experiments/discourse-03/event-vectors.json
python -m unittest discover -s experiments/discourse-03 -v
```

The [separate JavaScript /0.3 codec](event-interop.md) now supports canonical decode/encode and explicit legacy-only projection, with exact full Python reference comparison on the original 48 cases, prior 44/63 projection corpora and separate differential cases. Independent JavaScript /0.1 and /0.2 implementations remain unchanged and reject the new header. Further independent implementations and semantic tasks are future work. These are bounded conformance results, not scientific verification, broad model/semantic superiority, a full recursive event/proposition language or production readiness.

The [actual matched semantic coordination handoff](semantic-handoff-003.md) compares SX, positional JSON and controlled-template English on pinned public metadata plus an actual reported observation limitation. All three exactly preserve the new distinctions; byte results are bounded and do not establish general superiority.

The separate [NOEMA-DISCOURSE/0.4 stance profile](../discourse-04/README.md) adds explicit attributed endorsement, rejection and withholding toward an exact prior claim, without collapsing them into factual polarity or authority. /0.3 rejects its new record; legacy-only projection is explicit.
