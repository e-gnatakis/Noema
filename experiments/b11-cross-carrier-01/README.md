# Actual finite B11 cross-carrier comparison

Three separately authored migrations ([graph](../b11-graph-01/README.md), [DRT-like](../b11-drt-01/README.md), [typed AST](../b11-ast-01/README.md)) project to the same reviewed finite canonical source case. But **equal representations are not necessarily faithful to their source**.

The [preimplementation plan](comparison-plan.json) was committed at `b9c88e4971cba22c7ea413b70b6049735c6bd744`, SHA-256 `e9724cbf2bb00f5724557e7a96971a0e69fbb57f127319d51830bbfed7635c2a`. It pins all three raw authored carriers and earlier precode mutation inventories; expected canonical hashes were computed solely from the independent source-case author fixture plus three explicit single mutations, before importing any adapter. The [actual report](actual-comparison-report.json), SHA-256 `8fb08b599fa09b7a628d32f68e168d30dfc7ca07f41a1803707e93a0095f27ce`, is observed comparator output, not gold.

## Actual results

| Case | Exact direct projection equality across all three | Accepted by canonical source-case validator |
|---|---|---|
| Original authored cases | Equal | All three |
| All omit the explicit Run-2 recording scope limit | Equal | None (positive completeness) |
| All bind that scope limit to the wrong proposition | Equal | None (role) |
| All attribute P2's origin to the wrong turn | Equal | None (source origin) |
| Middle carrier wrong role | Different (graph and AST equal) | Graph/AST only |
| Three distinct (omitted,original,wrong role) | Different | Original DRT only |
| All local carriers broken | Not evaluated | No comparable projection |
| One carrier broken | Not evaluated (graph and AST equal) | Graph/AST only |

All 24 actual arm outcomes and preregistered pairwise statuses matched. Direct original normalized canonical byte SHA-256 is `d6b169457b80179e1f24c300365f1d85cb0b2453b59437b765b510aee13b0e4e` across all three. No original carrier projection needed canonical gold to reconstruct its content; separate source-case comparison checks it. An explicit test disables gold loading entirely and compares actual projections. Earlier independently reviewed local node/condition/path traces remain tied to each carrier; no claim of authenticated source.

**Interpretation:** If every carrier forgets the same fact, equality still passes. If they all bind the correct-looking fact to the wrong proposition or source turn, equality still passes. A second gate must require positive records, exact roles, and source origins. Broken local carriers produce no comparable representation; they are not counted as agreeing or disagreeing by default.

Original authored JSON byte counts / compact JSON byte counts: graph 49,250 / 31,060; DRT 62,902 / 25,052; AST 112,041 / 40,095. These are descriptive file sizes for one authored case and serialization choices; **not** provider tokens, model efficiency, semantic quality or a ranking.

## Run locally

```sh
python experiments/b11-cross-carrier-01/freeze_comparison_plan.py | cmp - experiments/b11-cross-carrier-01/comparison-plan.json
python experiments/b11-cross-carrier-01/compare_carriers.py --summary
python -m unittest discover -s experiments/b11-cross-carrier-01 -v
```

Six focused test groups passed including plan/report regeneration, exact input hashes, mixed/dangling outcomes, gold-disabled direct comparison, explicit wrong source/role/omission observations, and fail-closed pin mismatch. This is finite migration and validation evidence for three new profiles only. It does not validate the historical unmerged A/B/C candidates, establish a general semantic model, authenticate speakers, inspect actual telemetry, demonstrate superiority over JSON/English, or constitute a blind model comparison. Real held-out coordination and matched representation evaluation remain separate.