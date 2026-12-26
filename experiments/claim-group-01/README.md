# Compact native claim groups /0.1

The [fair natural-format comparison](../discourse-05/real-natural-007.md) found that native SX could convey all required facts yet use much more application data than natural English or ordinary JSON. An actual reply repeated the same metadata on many consecutive claims. Rather than discard meaning, this optional [grouped claim projection](SPECIFICATION.md) moves explicitly shared speaker, actor, mode, scope, certainty and ordered evidence references into a group frame, and shortens fact/count/quantity rows. It is an exact native append projection, not a new inference layer or arbitrary text translator.

## Try a fictional local example

From repository root:

```sh
cat > prior.sx <<'SX'
(hello NOEMA-DISCOURSE/0.4 demo a b)
(scope s1 a project demo)
(source e1 a https://example.org/report)
SX

cat > append.sx <<'SX'
(claim c1 a Lab reported s1 certain (fact ready sensor affirm) (evidence e1))
(claim c2 a Lab reported s1 certain (quantity offset sensor (rational -5 3) m (uncertainty not-stated)) (evidence e1))
SX

python experiments/claim-group-01/claim_group_cli.py pack --prior-file prior.sx < append.sx > compact.sx
python experiments/claim-group-01/claim_group_cli.py expand --prior-file prior.sx < compact.sx > expanded.sx
cmp append.sx expanded.sx
```

The header binds the exact prior SHA-256. One explicit group supplies shared metadata, then both rows retain unique IDs, predicate/polarity or exact signed rational/unit/uncertainty. Expansion reproduces the original native append bytes; no numerical rounding, implicit source scope, automatic conflict, authority, or hidden state.

Only fact/count/quantity claim append records are supported. Other valid native records and occurrence/observation/causal claim statements fail closed in this optional profile; send full native discourse when needed. Group wire and original native codec remain separate. A single claim can cost more to group than its ordinary native frame.

## Evidence

- Public spec frozen before implementation, commit `8d4d2c9fac595dfafdcb4c12f25cf16baffc1a26`.
- Independent fictional author fixture frozen at `59d811341dcbb37d8678f5de45be1e9a7b3d18cb`, SHA-256 `60cf8eb015cad3995b1f1bdf28184465b2148a370584a1a971bbb6c55a76a5af`: all 99 outcomes matched (5 rich exact roundtrips with full native normalized/state, 94 strict ValueError controls). Includes signed reduced rationals, unknown/not-stated/containing-range, Unicode, changed actor/scope/evidence ordering, nonadjacent recurring metadata, exact group framing, unsupported valid native records, malformed references/IDs/bounds.
- Four new groups passed, including 40 additional order/metadata roundtrip controls, 21 independent explicit native-validity controls and bounded CLI. 133 preceding coordination/discourse/guard/parallel tests passed separately. Test-only missing-module error before implementation was expected.

```sh
python -m unittest discover -s experiments/claim-group-01 -v
```

## Actual deterministic compression, not a new model trial

Applied to the **exact preserved native reply** from Real007, the implementation emitted 3,210 UTF-8 bytes versus the original 6,751 bytes, six explicit groups containing all 58 claims. Expansion reproduced the original byte string, and the original full normalized native ledger and state were exactly unchanged. This is measured **lossless wire reduction on the actual native data** (52.45%), not agent or provider quality.

Full-payload counterfactual includes replacing both actual native legends with sufficient group grammar plus exact prior digest, replacing original sender output **and** its forwarded content in the receiving prompt, preserving the rest of the original actual bytes and assuming the same receiving reply. The original natural English and ordinary JSON baseline replies were left completely unchanged.

| Application component | Original actual native | Counterfactual grouped native |
|---|---:|---:|
| Sender prompt (including legend) | 5,305 | 5,271 |
| Sender reply | 6,751 | 3,210 |
| Receiver prompt (includes forwarded message and legend) | 14,460 | 10,788 |
| Receiver reply (held fixed) | 1,720 | 1,720 |
| Wrappers (held fixed) | 510 | 510 |
| **Full chain** | **28,746** | **21,499** |

The calculated full cold payload decreases by 7,247 bytes (25.21%) relative to original native. It **still exceeds** the actual ordinary JSON total of 17,801 bytes by 20.77% and the actual natural English total of 15,978 bytes by 34.55%. No compact sender or receiver has been dispatched in this measurement, so no observed model-fidelity, token/cost or superiority claim follows. Original Real007 results and scores remain unchanged. Dropping required semantics or retrospectively compressing the baselines would not be a valid improvement.

No private research transcript is published. This optional protocol preserves exact typed claims but does not expand the subset of native expressivity, establish truth, authenticate agents, or confer authority.
