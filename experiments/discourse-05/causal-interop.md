# Independent JavaScript causal interop (/0.5)

The JS native parser/encoder and ordered reducer extend the existing JS stance profile. Prior records retain exact semantics. Causal references are validated against the same immutable history, require two distinct prior same-outer-scope affirmed occurrence claims, and never redirect to successors. Relation state and explicit query/answer lifecycle are separate from endpoint lifecycle. No causal closure, physical inference, co-reference, timing inference, truth or authorization is established.

Before JS implementation the complete Python reference was frozen at commit `683618f6fd7106270b14e5f92d26169d1add752a` from merged Python `6fde5afc51aadb2b6d53db1d1a3475dc277d22cf`. Fixture SHA-256 `5b1b2ef8c67890dae8b6e51c763f74d3aa16338fbaf5834dfc431fa0a5fd41c8`. The original independent grammar-author case expectations were unchanged, and the complete Python output freeze is a reference comparison, not new independent semantic gold.

- 48 original cases: 14 exact full normalized/state matches and byte-identical native roundtrips; 34 invalid cases rejected.
- Prior 48 stance cases: 14 exact projections and 34 rejects. Earlier /0.3 corpus: 47 ordinary (12 exact projections,35 rejects), plus explicit historical version transition. Earlier 44 quantity/63 legacy cases: 14/19 exact original projections; 30/44 reject.
- 200 additional deterministic postfreeze differential cases: 100 valid historical endpoint interleavings exactly match full Python normalized/state and roundtrip, 100 invalid source or denied/future anchor substitutions rejected. Separate tests check mixed exact rational and observation states, no inferred closure, relation correction and stale/reanswer, historical endpoints unchanged and explicit projection failures.
- Malformed normalized records and CLI UTF-8/duplicate/oversized inputs fail closed.

```sh
python experiments/discourse-05/freeze_js_causal_reference.py | cmp - experiments/discourse-05/causal-js-reference.json
node --test experiments/discourse-05/test_causal_decoder.mjs
```

All examples are fictional. Neither runtime validates scientific causal truth, authenticates sources or agents, nor demonstrates general communication superiority. B11 canonical conformance, distinct candidate projection, plural alternatives, and participant-specific correction proposal/adoption remain a separate unresolved research contract.
