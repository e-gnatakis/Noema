# Explicit attributed stance — experimental NOEMA-DISCOURSE/0.4

An experimental native record for a person's or agent's reported attitude toward an exact prior claim: endorse, reject or explicitly withhold endorsement. This addresses an identified non-endorsement/attribution gap from earlier B11 and Run 002 research. It does not confuse rejection with a new negated proposition, withholding with mere absence, or an endorsement with scientific verification. No authority, consensus aggregation, latest actor attitude or automatic truth is established.

See the [preimplementation specification](SPECIFICATION.md) for wire and normalized grammar, exact same-scope prior claim/source references, actor versus transmitting speaker, reported mode/certainty, immutable target history and exact legacy-only projection. Older /0.1–0.3 files and their canonical wire forms remain unchanged.

## Try it locally

Python 3.12; standard library only.

```sh
python experiments/discourse-04/stance_cli.py both <<'SX'
(hello NOEMA-DISCOURSE/0.4 demo a b)
(scope s1 b sample sample-A)
(source e1 b https://example.org/report)
(claim c1 b Author reported s1 certain (fact calibrated sensor affirm) (evidence e1))
(stance t1 a Reviewer reported s1 certain c1 withhold (evidence e1))
(claim c2 b Author reported s1 certain (fact calibrated sensor deny) (evidence e1))
(correct r1 b Author c1 c2 (evidence e1))
SX
```

This fictional demo preserves the exact target `c1` of `t1`, with derived `stance_target_states: {"t1":"superseded"}`. It does not endorse or reject c2, invent another claim, or substitute the successor for c1. A withheld endorsement is not a denial or merely an uncertain result. MODE/CERTAINTY describe the reported stance, not the underlying claim. The stance record cannot be a direct dependency/answer, conflict/correction/withdrawal target or an authority grant. A claim's prior state can be active, superseded or withdrawn at the time of a stance; the final target state is derived without redirecting the exact history.

Commands `decode`, `check`, `both`, `encode` preserve exact canonical /0.4 records. `project03` works only if no stance record occurs anywhere and complete earlier records/state agree after version header change; `project02` and `project01` additionally require the relevant earlier legacy-only projections. No profile silently maps a stance into a fact or claim. Exit 0 successful designated operation, 2 malformed/incompatible. Canonical library decoding rejects a terminal LF; the CLI removes at most one final LF as transport. Source URLs are syntactic references and never opened.

## Frozen conformance and version-transition check

A fresh independent grammar-only internal author (written contract, no runtime source/tests) supplied 24 fictional cases with exact expected normalized stances and final state. A separate pre-code boundary generator supplied another 24. Combined 48-case fixture SHA-256 `dd526eca9cf657e9d750a08d0f63fd698f502a1fd828e2c58b72db871a8e383b` was frozen before implementation. All **48/48** expected labels and stance/state values matched: 14 valid exact native roundtrips and 34 rejects. No independent expected fields were altered after code.

The earlier quantity 44 and /0.1 legacy 63 cases retain exact normalized/state and projection outcomes under compatible version substitution (14/19 original wire strings, 30/44 rejects). The /0.3 corpus has 48 cases, of which 47 are ordinary header-substitution checks (12 valid byte-identical /0.3 projection, 35 rejects) and one explicit historical version-transition control.

That control was originally an invalid /0.3 input because its header used the then-unknown /0.4 version. The first legacy test harness incorrectly counted that unchanged /0.4 input as a /0.3-to-/0.4 substituted negative after /0.4 had been defined, yielding a test failure even though the new profile's independently expected 48 cases passed. The original fixture remains unchanged. The corrected test explicitly verifies that the old /0.3 decoder rejects the original future-version header, while /0.4 now accepts its compatible content and projects it exactly to /0.3. This is a version-context harness correction, not a decoder relaxation or a post-code gold change.

Additional checks include interleaving stance reports before and after a claim correction (60 deterministic cases), exact historical target and inherited views, wrong kind/scope, invalid normalized records, and fail-closed CLI input. When a transcript contains no stance records, the extension view is omitted so normalized/state equality remains exact for legacy-only projection. All cases are fictional; no stance is inferred from real AXIOM ACCEPTED results or Library metadata flags.

```sh
python experiments/discourse-04/freeze_stance_vectors.py | cmp - experiments/discourse-04/stance-vectors.json
python -m unittest discover -s experiments/discourse-04 -v
```

A separate JavaScript implementation provides the same commands using `node experiments/discourse-04/stance_decoder.mjs`. It extends the earlier native JS direct event reducer, independently of the Python stance-filter/prior-reducer design. See [interop evidence](stance-interop.md). Actual explicit self-reported stance studies remain future work. These are bounded conformance results, not proof of scientific truth, independent authority, cross-provider superiority, consensus or a ratified production language.
