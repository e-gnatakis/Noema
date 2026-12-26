# Exact attributed causal claims and open queries (experimental /0.5)

A recorded occurrence and an assertion that it caused another event are different claims. NOEMA /0.5 can report both and preserve an unresolved causal question without treating occurrence, correlation, a denial or an answer as scientific causal proof.

[Specification](SPECIFICATION.md) defines exact ordered prior affirmed occurrence claim references, common outer claim scope, separate embedded event scopes, speaker, actor, mode, certainty and evidence. Historic endpoints remain exact even after correction or withdrawal. A causal statement's affirm/deny is the reported relation polarity, never an inferred occurrence polarity. Denied occurrence anchors, observation acts, causal endpoints that are other causal claims, and other kinds are unsupported. No transitive closure, temporal ordering, co-reference, automatic resolution, truth or authority is inferred.

## Try it locally

```sh
python experiments/discourse-05/causal_cli.py both <<'SX'
(hello NOEMA-DISCOURSE/0.5 demo a b)
(scope s1 b sample sample-A)
(source e1 b https://example.org/report)
(claim c1 b Author reported s1 certain (occurrence (event raised input s1) affirm) (evidence e1))
(claim c2 b Author reported s1 uncertain (occurrence (event changed output s1) affirm) (evidence e1))
(open q1 a s1 (causal c1 c2) unknown_evidence)
(depend d1 a s1 report resolved q1)
SX
```

This fictional example leaves `q1` unresolved and `d1` unknown. The output shows original endpoint claim states, not actual event truth. A certain reported causal claim with precisely the same ordered pair and scope can answer only via an explicit answer record; then the dependency is met in the discourse state only. The relation claim may be affirmed or denied. A later correction/withdrawal of the answering relation can make that answer stale; an endpoint's later lifecycle is separately recorded and never redirects or discards the original references.

Commands: `decode`, `check`, `both`, `encode`, `project04`, `project03`, `project02`, `project01`. Lower-profile projection fails if causal content occurs, and inherited projection rules continue to apply. Existing canonical library/CLI transport and resource bounds hold. No URL is fetched.

## Verification

The exact specification was committed before independent author/code. A grammar-only internal author created 24 fictional cases (8 valid,16 reject), and another pre-code boundary generator added 24 (6 valid,18 reject). Frozen combined fixture SHA-256 `282616e13c8e5405e476f8dc491e0ec2606643d42651e0861187ad25520fdef8`. All 48 expected labels and full expected causal/state values matched: 14 valid exact wire roundtrips and 34 rejects. No author gold was altered.

All 48 earlier /0.4 stance cases retain exact accepted states/projections (14) or rejects (34); earlier /0.3 corpus has 47 ordinary cases (12/35) plus the preserved historical version transition (old /0.3 rejected the then-future /0.4 header, /0.4 recognizes it, /0.5 requires its own header and preserves its content). Earlier 44/63 quantity/legacy cases retain exact compatible wire projection (14/19) and reject (30/44). Additional checks include 60 deterministic historical target interleavings, explicit unknown causal questions without transitive inference, reversed correction rejection, strict normalized input and CLI errors.

```sh
python experiments/discourse-05/freeze_causal_vectors.py | cmp - experiments/discourse-05/causal-vectors.json
python -m unittest discover -s experiments/discourse-05 -v
```

The separate JavaScript implementation provides the same commands using `node experiments/discourse-05/causal_decoder.mjs`. It extends the existing direct JS ordered ledger without changing earlier profiles or Python sources. See [interop evidence](causal-interop.md). This is bounded conformance on fictional examples. It does not complete the B11 semantic-conformance contract, whose candidate projections, plural alternatives, and participant-specific proposal/adoption remain separate work. There is no independent physical validation, authority, causal inference, broad communication superiority or ratified production language.
