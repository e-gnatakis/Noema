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
## Optional compact decision view

If a receiving agent already has the exact canonical prior digest and raw dependency state, it does not need the entire diagnostic report just to receive the new decision labels. The distinct [DECISIONS/0.1 projection](DECISION-PROJECTION-SPEC.md) transmits a version, the exact prior SHA-256, and the sorted IDs blocked by the explicit policy. Full diagnostics (including supporting claim and conflict IDs) remain available through the existing guard command; neither the prior nor its default behavior changes.

```sh
# prior.sx is an already validated native /0.4 or /0.5 transcript.
python experiments/dependency-guard-01/guard_projection_cli.py project < prior.sx > projection.json
python experiments/dependency-guard-01/guard_projection_cli.py replay --projection-file projection.json < prior.sx
```

`apply` (Python API) reconstructs the labels over an independently known digest and raw map, rejecting unknown, duplicate, non-met overrides and noncanonical or mismatched input. A coherent but false projection can still pass this binding check. `replay` recomputes the original full policy and rejects a false addition or omission. Neither operation authenticates the source, grants permission, or proves underlying truth. A compact view is label-preserving, not a reversible compression of all diagnostics.

The independent fictional author fixture was frozen before implementation, commit `782f07cb78f153f42d218f3977ec58e289b5739b`, SHA-256 `d633b422c95fe95ed0f0b7d094ba32fd62edaf549b83bce2214d391f68d8fbf2`. All 104 exact outcomes matched (31 valid / 73 rejected), including coherent false additions/omissions accepted by the limited apply operation but rejected by replay. All 48 older guard cases retained their exact expected behavior; added 100 additional deterministic randomized raw-map label controls, non-JSON Python type and strict bounded CLI tests. The 11 guard test groups and 117 preceding coordination/discourse tests were run separately and passed. Initial test-only import failure was expected (module not yet implemented); independent gold was unchanged.

### Counterfactual transport cost, not a new model trial

The complete [Real005 machine-aided trial](real-guard-005.md) had byte-identical paired answers without a measured fidelity gain. The new implementation was separately applied offline to all three actual preserved canonical priors and reproduced their exact full guard decision labels. Each canonical compact wire was 131 bytes. Replacing only the original full guard prompt line (1,786 bytes) with the compact wire, explanatory line label and an explicit recipient legend (408 bytes total) reduces that line by 1,378 bytes (77.16%). The original raw-state mapping and everything else, including the actual replies, remain unchanged in this calculation.

| Full chain UTF-8 application bytes | Actual full guard | Counterfactual compact guard if same reply |
|---|---:|---:|
| SX | 23,404 | 22,026 |
| Positional JSON | 25,440 | 24,062 |
| Controlled English | 24,688 | 23,310 |

This is an offline replacement measurement, not an actual compact-prompt exchange, quality gain, token or billing saving. The same compact view and legend were used for all three formats. The complete original guard report and its diagnostics stay unchanged and available. Manual policy remains cheaper on this task; no default adoption is implied.
