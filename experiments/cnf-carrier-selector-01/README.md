# Shortest verified carrier for typed CNF reports

Choose the smaller compatible package, **not necessarily the native syntax**. This optional local Python tool compares two supplied encodings of the exact same typed CNF verifier report metadata: existing NOEMA row bundles and ordinary named bound JSON. Both must validate and yield identical reports and explicit attribution. It never silently downgrades missing fields, guesses a recipient's profile or accepts a hash as evidence that the recipient actually has the context.

## Try it locally

From the repository root, Python 3.12+ (standard library only):

```sh
python -m unittest discover -s experiments/cnf-carrier-selector-01 -v
```

The test executes the actual selector and receiver on an independently frozen public example in both cold and warm cache conditions, including full raw package equality. To inspect one cold example yourself, extract the fixture's exact bytes:

```sh
python - <<'PY'
import json
from pathlib import Path
src = Path("experiments/cnf-carrier-selector-01/author-cases.json")
f = json.loads(src.read_bytes())
s = f["scenarios"]["one_cold"]
d = {**f["datasets"][s["dataset"]], "capabilities": s["capabilities"]}
out = Path("carrier-demo")
out.mkdir(exist_ok=True)
for k in ("manifest", "prior", "schema", "wire", "bound_json", "capabilities"):
    (out / k).write_bytes(d[k].encode("utf-8"))
PY
tool=experiments/cnf-carrier-selector-01/carrier_selector_cli.py
python "$tool" select --manifest-file carrier-demo/manifest \
  --prior-file carrier-demo/prior --schema-file carrier-demo/schema \
  --row-file carrier-demo/wire --bound-json-file carrier-demo/bound_json \
  --capabilities-file carrier-demo/capabilities
python "$tool" select --emit-package --manifest-file carrier-demo/manifest \
  --prior-file carrier-demo/prior --schema-file carrier-demo/schema \
  --row-file carrier-demo/wire --bound-json-file carrier-demo/bound_json \
  --capabilities-file carrier-demo/capabilities > carrier-demo/delivery
python "$tool" receive --capabilities-file carrier-demo/capabilities < carrier-demo/delivery
```

The first command reports the exact per-carrier byte accounting and chooses bound JSON. The second emits the exact selected package. The recipient checks the raw capability declaration, context/payload digests, lengths, framing, supported carrier and reconstructed typed contract result. The API returns required actual context bytes to the caller; it does not persist them automatically. A warm caller supplies exact declared cache bytes via `--cache KIND=PATH` (see [specification](SPECIFICATION.md)); matching hashes without actual bytes are insufficient.

## Measured bounded machine transport

Each total counts the **raw capability declaration once**, exact canonical header and framing LF, only genuinely missing context bytes, and exact supplied carrier payload. Both formats use the same raw length framing; neither is penalized by escaping. Local selection telemetry is not transmitted.

| Public held-out fixture | Bound JSON bytes | Native row bytes | Choice |
|---|---:|---:|---|
| One report, cold | 3,246 | 3,766 | JSON |
| One report, manifest cached | 2,267 | 2,787 | JSON |
| One report, warm | 2,454 | 1,849 | Row |
| Three reports, cold | 7,296 | 6,791 | Row |
| Three reports, manifest cached | 4,741 | 4,236 | Row |
| Three reports, warm | 4,928 | 2,665 | Row |

The one-report subset includes an actual scoped report and an unrelated prior claim; the three-report case uses the public CNF contract fixture, not synthetic padding designed to make either carrier win. A separate artificial exact 3,766-byte tie checks the documented deterministic JSON choice only. Both supported carriers are eligible in the table; unsupported carriers are excluded. The bounded minimum is over the current supplied valid candidates and explicit current cache, **not** an optimization over future caching or network overhead.

### Offline replay of actual earlier messages

In a separate preregistered offline comparison, the three actual native sender bundles from [Real008](../row-schema-01/real-reuse-008.md) were paired with freshly deterministic bound JSON generated from their identical normalized report records and attribution. This new bound JSON is **not the original legacy JSON sender output**, which did not carry equivalent attribution. All nine cold/partial/warm selection and recipient results matched the frozen predictions; comparison against the supplied pinned source reports was MATCH. No new model call or original answer repair.

| Actual source task replay | Cold JSON/row | Manifest cached JSON/row | Warm JSON/row |
|---|---:|---:|---:|
| Source boundaries | 8,308 / 7,673 | 4,764 / 4,129 | 4,951 / 2,605 |
| Proof diagnostics | 8,456 / 7,786 | 4,820 / 4,150 | 5,007 / 2,557 |
| Witness and proof | 8,525 / 7,881 | 4,873 / 4,229 | 5,060 / 2,624 |

These exact machine transport comparisons do not infer model tokens, provider fees, original full application prompt/reply costs, network latency or general language superiority. Actual full application comparison previously favored ordinary JSON over native in Real008; this tool does not rewrite that finding.

## Choose for the real channel

The [actual Real010 cross-project intake and equal standard gzip comparison](real-data-plane-010.md) found the raw native choice can be wrong for compressed transmission: ordinary JSON used fewer compressed bytes in the cold source case. For local known file-separated receivers, the existing direct typed contract may avoid unnecessary envelope overhead. This selector still compares raw exact bytes; it does not optimize compression or hidden installation costs. Use the smallest sufficient supported channel, including JSON where it wins, and skip model calls for deterministic work.

The [offline ordinary-tokenizer proxy](tokenizer-proxy-012.md) likewise found that smaller raw bytes and payload tokens do not imply smaller full cold text: named JSON had fewer `o200k_base` proxy tokens after full required context. Three explicitly warm cases favored native. The selector still measures raw bytes only, not tokens or provider cost.

## Acceptance and boundaries

The grammar and contract stay unchanged. Independent preimplementation freeze: 209 outcomes (77 exact successes, 132 refusals), checking real cache bytes and stale pins, support, both semantic/attribution results, recipient framing, exact raw package and state, malformed or tampered inputs, and coherent false metadata. A self-consistent valid but false report can pass transport/contract; the separate existing raw-report comparison can distinguish MATCH from MISMATCH or unavailable evidence. Transport digests are not signatures, authentication, mathematical proof or authorization.

See [exact specification](SPECIFICATION.md), [frozen controls](author-cases.json), and [independent author note](author-note.txt).
