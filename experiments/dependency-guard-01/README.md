# Optional conflict-aware dependency decision policy /0.1

The existing raw discourse state deliberately preserves explicit conflicts separately from dependency readiness. [Real004](../discourse-04/real-coordination-004.md) observed an active certain positive claim whose direct dependency was met despite an explicit live conflicting claim. All actual downstream participants recognized that raw state and rejected the explicit experimental conflict-safe gate; no actual unsafe decision occurred.

[This separate optional policy](SPECIFICATION.md) re-decodes an exact native /0.4 or /0.5 transcript, copies raw dependency states unchanged, identifies the exact supporting claim (including last explicit answer of a resolved question), lists only explicit live conflicts on that claim, and reports blocked_live_conflict when a raw met dependency encounters such a conflict. Raw unmet/unknown remain unchanged; historical conflicts do not block and no inference from opposite claims without explicit conflict, stance/observer roles, or successor substitution. Policy satisfaction is **not authorization or truth**.

## Try it locally

```sh
python experiments/dependency-guard-01/guard_cli.py check <<'SX'
(hello NOEMA-DISCOURSE/0.4 demo a b)
(scope s1 a project demo)
(source e1 a https://example.org/report)
(claim c1 a Author reported s1 certain (fact ready build affirm) (evidence e1))
(claim c2 b Reviewer observed s1 certain (fact ready build deny) (evidence e1))
(conflict f1 a c1 c2)
(depend d1 a s1 release affirm c1)
SX
```

This fictional demo reports raw d1=met, supporting claim c1, live conflict f1, guarded_state blocked_live_conflict, policy_satisfied false, authorization_established false. Existing profile decoder/checker output remains unchanged.

## Evidence

Preimplementation spec `6c91b8e222d4e0ae8ac80b37a1d4f3dad89cca`, independent grammar-only author 24 fictional cases (15 valid/9 negative), plus 24 independent boundaries (13 valid/11 negative) frozen at `b56886afaeecde2f2226e2ebf5d6d95bd2d29d72`, SHA-256 `15bcd83fc570bcf3294e12bbc17cb8a418ba8f9cd60c3970e679ad29b0920458`. All 48 expected labels matched first implementation (28 exact raw/guard/support/conflict decisions,20 rejected). Tests also verify old raw state unchanged, 60 historical/uncertain/opposite interleavings, direct and resolved-question conflict, stale/reanswer, /0.5 causal answer, no conflict inference from stance, strict CLI and source limits. 6 local test groups passed.

```sh
python experiments/dependency-guard-01/freeze_guard_vectors.py | cmp - experiments/dependency-guard-01/guard-vectors.json
python -m unittest discover -s experiments/dependency-guard-01 -v
```

Separate post-study deterministic application to the three actual preserved Real004 native chains produced the same guard decision: raw met dependency now reported blocked_live_conflict under this optional policy; raw unmet dependency unchanged; no authorization. Original trial messages, raw state and scores are unchanged. This is not a new model trial or evidence of improved agent decision quality. No private transcript published.

This narrow explicit policy is not a general safety verifier. Absence of a declared conflict is not proof of no disagreement; even a policy-satisfied dependency is not permission. Evidence, real-world safety and authorization remain separate. No underlying scientific truth, provider or broadly superior language claim.