# Public authored Palmer quantity example

These two exact artifacts are a stable, reproducible **authored source report**, not a private agent transcript, a model-generated benchmark result, a raw measurement or scientific verification. The normalized JSON contains exactly three records: sample scope, pinned source reference and attributed reported quantity. It preserves the exact metric, subject, unit, value and uncertainty label for a separately declared cross-project binding. The file itself grants no authority.

| Artifact | Exact SHA-256 | Bytes |
|---|---|---:|
| [Native /0.2 SX](palmer-reported-quantity.sx) | `b0e0be2ea8cc8c61ed738ff1f62acc56160453b4fc7ac31dc28647fdbcc18aa0` | 430 |
| [Normalized JSON](palmer-reported-quantity.json) | `f8568e2a3b620794d97d3e25e103bfe908e1505061c5d33e882bdff57dd79e2b` | 1,080 |

Both files include exactly one final LF as a transport convention. The normalized artifact is the Python CLI's exact pretty-printed ASCII JSON serialization (not the compact sorted canonical JSON used for receipt hashes). A caller that pins this artifact SHA must use the exact bytes, not a reformatting.

The underlying [public pinned result](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/data/palmer-penguins/result.json) has SHA-256 `561ad242c3a9ddca36c864307bea7f1a0fd03afea3a9ca9092f3a98243de45fb` and Git blob `97c71d1fe1728a4d5427c85885eba7b71ac10b31`. It reports Adelie complete-case male-minus-female mean body mass **49250/73 g**, 73 female and 73 male included records. The NOEMA representation records actor `Library`, speaker `b`, mode `reported`, sample scope `palmer-adelie-complete-male-female`, metric `sample-mean-body-mass-difference`, subject `Adelie complete male minus female`, unit `g`, uncertainty `not-stated`, claim `c1` and evidence source `e1`. No unit conversion, uncertainty estimate, population or causal statement is inferred.

## Reproduce exact files locally

```sh
python experiments/discourse-02/export_palmer_report.py sx | cmp - experiments/discourse-02/examples/palmer-reported-quantity.sx
python experiments/discourse-02/export_palmer_report.py json | cmp - experiments/discourse-02/examples/palmer-reported-quantity.json
python experiments/discourse-02/quantity_cli.py decode < experiments/discourse-02/examples/palmer-reported-quantity.sx | cmp - experiments/discourse-02/examples/palmer-reported-quantity.json
node experiments/discourse-02/quantity_decoder.mjs encode < experiments/discourse-02/examples/palmer-reported-quantity.json | cmp - experiments/discourse-02/examples/palmer-reported-quantity.sx
```

The exporter renders the authored public report only. The optional [source-report demo](../README.md#actual-public-sample-source-report) checks exact pinned input bytes and source field equality separately; it still does not recompute the raw scientific calculation. Any verifier that independently recomputes the underlying arithmetic must record that distinct evidence and exact task binding. The NOEMA report/decoder does not automatically endorse an AXIOM verdict, promote a Library record or establish scientific truth.
