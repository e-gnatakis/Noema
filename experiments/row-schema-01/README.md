# Explicit reusable typed rows (experimental)

A row schema declares the vocabulary and order of each supported claim group. Repeated typed slots are explicit. The sender supplies the actual values, metadata, evidence IDs and sequential claim-ID range. The receiver needs the exact same schema and native prior. Expansion reconstructs the exact original native bytes; it does not infer a fact from a source or authenticate it.

## Try it locally

From the repository root, extract a fictional conformance example and run both directions:

```sh
python - <<'PY'
import json
from pathlib import Path
case = json.loads(Path("experiments/row-schema-01/row-author-cases.json").read_text())["cases"][0]
for key in ("prior", "schema", "append"):
    Path("/tmp/noema-row-" + key + ".sx").write_text(case[key] + "\n")
PY
python experiments/row-schema-01/row_cli.py pack \
  --prior-file /tmp/noema-row-prior.sx --schema-file /tmp/noema-row-schema.sx \
  < /tmp/noema-row-append.sx > /tmp/noema-row-packed.sx
python experiments/row-schema-01/row_cli.py expand \
  --prior-file /tmp/noema-row-prior.sx --schema-file /tmp/noema-row-schema.sx \
  < /tmp/noema-row-packed.sx > /tmp/noema-row-expanded.sx
cmp /tmp/noema-row-append.sx /tmp/noema-row-expanded.sx
python -m unittest discover -s experiments/row-schema-01 -v
```

See the [specification](SPECIFICATION.md) for precise framing, types, limits and failure behavior. Only fact/count/quantity claim appends over native /0.4 or /0.5 are supported. Missing or ambiguous templates, repeated-slot mismatch, arbitrary/gapped IDs and invalid native semantics fail closed. Keep full native discourse for unsupported appends.

## Verification

The independent author wrote the cases against the written specification before implementation. The spec was clarified to show a valid sorted example first; the author corrected a quoted polarity token before freeze. The frozen fixture (SHA-256 `ddfa139c961ab9040345344ce367bdf9f019e66c199660b407eaed32bf440f77`) contains 107 outcomes: 7 exact rich round-trips with full native normalized ledger/state expectations and 100 rejections. An additional 47 independent labels check whether the old native transcript itself is valid; 30 programmatic reuse/order cases and CLI checks exercise the codec. The first test run intentionally failed before the module was implemented. Existing native codecs are unchanged.

## Cost observation: offline, not another agent trial

Real007's actual native reply, with 58 claims in six metadata groups, was packed offline using a fixed task-derived schema containing field vocabulary and structural uncertainty tags, not actual source statuses, digests or numeric results. Exact original native append and full native ledger/state were recovered. This demonstrates that one observed reply fits the schema; it does not establish that fresh tasks or agents will.

| Representation | Sender reply bytes | Full application bytes |
|---|---:|---:|
| Actual native | 6,751 | 28,746 |
| Actual ordinary JSON | 2,811 | 17,801 |
| Actual natural English | 1,960 | 15,978 |
| Offline grouped native counterfactual | 3,210 | 21,499 |
| Offline typed row cold counterfactual | 1,224 | 23,025 |

Cold row accounting includes the complete explicit 2,390-byte schema and sufficient grammar/task guidance in both prompts, exact prior and schema hashes, the replacement reply in both sender and receiver stages, and unchanged common receiver answer/other application bytes. Components: sender prompt 8,142, sender reply 1,224, receiver prompt 11,429, receiver reply 1,720, wrappers 510. Cold rows are **larger than both actual natural baselines and the grouped counterfactual** despite the smallest raw wire here.

A hypothetical installed-context calculation replaces each full legend by an explicit installed reference (486 and 401 bytes). Per task: sender prompt 4,432, reply 1,224, receiver prompt 7,830, reply 1,720, wrappers 510 = 15,716 bytes. This assumes both participants already received exactly the reusable schema and grammar. One-time installation cost for each: 3,968 prompt + 261 wrapper + 89 assumed acknowledgment = 4,318 bytes; total 8,636. The amortized row estimate is 15,716 + 8,636/N (N equivalent-volume tasks).

This is only an optimistic comparison against the original **cold** baselines: 5 tasks to fall strictly below original cold JSON, 33 for cold English. They too can reuse instructions; no fair warm advantage has been established. No new model calls, no installed-context result, no token/provider cost estimate, and no new semantic or scientific conclusion. A fresh comparison would require genuinely distinct tasks using the same installed schema and giving natural baselines the same reusable instruction opportunity.

## Subsequent actual reuse trial

[Real008](real-reuse-008.md) tested genuine installed-schema reuse across three separate source tasks with matched reuse opportunity for ordinary JSON and natural English. Native raw replies were smaller, but actual complete application bytes remained larger than both. Native and JSON achieved exact receiving answers; English exhibited a repeated missing identity field. No general superiority established.

## Efficiency-specific preflight

[Preflight 009](efficiency-preflight-009.md) reconstructed exact shared priors and used explicit shared flags across three six-report public source batches. Complete prospective application cost remained larger than compact named JSON and labeled English once installation was included. No live model trial was warranted on this evidence.
