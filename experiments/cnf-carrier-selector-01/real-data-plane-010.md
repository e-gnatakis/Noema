# Real010 — efficient local data-plane handoff, without a model call

## Why this test

Previous actual model exchanges found that native raw row messages could be smaller but that full application traffic often favored ordinary JSON or natural English. This test asks a narrower practical question: can a real cross-project typed report intake avoid unnecessary data transfer and unnecessary model use while preserving every required report field and source declaration?

The input is the existing public [Library–NOEMA–AXIOM CNF association](https://github.com/e-gnatakis/LibraryOfAlexandriAI/tree/7cf1ae2b60ef8ba96c0974d560eb96f2ab73eab4/experiments/noema-cnf-bridge), not newly authored favorable examples. It contains original native and ordinary bound JSON carriers, three literal UNSAT assertions, their submitted evidence, archived native verifier reports and the earlier actual independent AXIOM recheck. The bounded selector is from stable NOEMA [#88](https://github.com/e-gnatakis/Noema/pull/88). All 21 archive files were independently pinned and checked before execution. Exact comparison and an independently authored decision view and answer were frozen before the following local execution; independent replay then reproduced the saved result byte-for-byte.

## Observed transport and contract results

Each framed arm used actual separate local sender/receiver CLI processes, empty recipient context cache and the exact delivered package bytes. The ordinary-only arm declares only bound JSON, not an unnecessary native capability, and transmits the shortest supplied valid bound JSON (one final LF removed; exact typed result unchanged). Direct arms use the existing typed contract CLI with separately supplied raw files and no selector capability or receipt envelope. These are local process boundaries, not measured network transfers.

| Actual workflow | Capability | Receipt/framing | Context | Payload | Total bytes |
|---|---:|---:|---:|---:|---:|
| Adaptive framed, selects native row | 171 | 817 | 4,411 | 1,392 | **6,791** |
| Ordinary-only framed, compact JSON | 148 | 570 | 2,651 | 3,903 | **7,272** |
| Direct typed native, files already separated | — | — | 4,411 | 1,392 | **5,803** |
| Direct typed named JSON, files already separated | — | — | 2,651 | 3,903 | **6,554** |

- Adaptive framed is 481 bytes (6.61%) smaller than the shorter ordinary-only framed alternative. With exactly the same two-carrier declaration, the compact named candidate would be 7,295 bytes; the ordinary-only alternative is the fairer shortest framed baseline.
- Adaptive framed is **237 bytes (3.62%) larger** than direct typed named JSON when the file separation and recipient contract already exist. Direct typed native is 751 bytes (11.46%) smaller than direct typed named on this source only. The direct rows omit capability/receipt/file framing; they are not interchangeable with a channel requiring those protections. They still validate exact complete report/attribution semantics locally.
- All four resulting typed reports and attribution match exactly; all three recorded raw reports compare MATCH in each arm. These are report and source-pin comparisons, not source identity authentication or a new AXIOM proof replay.

The table is one-way raw application machine data only. Local selection/receive CLI outputs were respectively 832/4,438 bytes for adaptive and 675/4,445 for named-only; direct local result outputs were 4,225 each. They were not transmitted in the one-way package. The 61,421-byte pinned source inventory and 2,774 bytes of exact raw reports checked locally are accounted separately and not claimed transferred or model-visible. No compression, latency, throughput, provider tokens or monetary savings are inferred from the raw table.

## Separate the data plane from the decision

All four full typed results were retained. A fixed task-specific projection from each actual validated result plus the same locally available pinned association produced the same 975-byte decision view, with relevant submitted evidence fields and the separately archived AXIOM outcome. Complete finite Boolean enumeration was recomputed from each exact two-variable source assertion (four assignments each); the result matched the archived finite-source check.

| Claim | Archived AXIOM result on submitted evidence | Separate exact finite source check |
|---|---|---|
| distributed-contradiction | ACCEPTED, three-step resolution proof of stated UNSAT | 0 satisfying assignments |
| satisfiable | REJECTED, submitted satisfying assignment | 1 satisfying assignment |
| invented-resolvent | INCONCLUSIVE, invalid declared resolution step | 1 satisfying assignment; not a valid submitted refutation |

The last distinction matters: an independent finite witness does not turn the invalid submitted proof into an accepted proof or an actual submitted witness. All claims remain noncanonical. No source authenticity, new scientific result or publication permission is established.

For this particular triage task every decision follows an explicit fixed rule. The same deterministic 1,044-byte answer was produced by all four arms and matched the independent frozen exact answer. A prospective common model prompt was 2,768 bytes; it was **never sent**. Actual model invocations, application-visible model prompt bytes and reply bytes were all **zero**. This is a practical avoidance of unnecessary model work, not a model-quality or token-efficiency experiment. The 975-byte decision view is intentionally not a lossless replacement for the complete typed record, which remains available for other tasks.

## Standard compression changes the ordering

A separate preregistered offline comparison applied the same ordinary deterministic gzip (level 9, mtime 0, Python 3.12.16/zlib runtime 1.4) to the exact logical messages, including full gzip member headers and trailers. Each capability and selected delivery was compressed as a separate message; direct input files were compressed individually under the existing file-separated premise. A separate hypothetical grouping explicitly includes a 4-byte component count and 8-byte length per component, then gzip of that complete framed sequence. Grouping adds 20 raw framing bytes for two components and 36 for four. It is not the existing delivery protocol or an observed network transfer. Every exact original part was restored by decompression (plus unframing for the grouped sequences).

| Actual Real010 input | Raw bytes | Separate gzip members | Grouped gzip incl. lengths |
|---|---:|---:|---:|
| Framed adaptive native | 6,791 | 2,173 | 2,098 |
| Framed ordinary-only JSON | 7,272 | **1,835** | **1,752** |
| Direct typed native | 5,803 | 2,419 | 1,701 |
| Direct typed named JSON | 6,554 | **2,125** | **1,430** |

**Ordinary JSON wins under both compression treatments**, reversing the raw ranking. Framed native is 18.42% larger with separate gzip and 19.75% larger grouped; direct native is 13.84% and 18.95% larger respectively. This is a material limitation of choosing carriers solely by raw size when the actual channel compresses.

The same equal compression treatments were applied to the nine earlier [Real008 equivalent-bound transport replays](README.md#offline-replay-of-actual-earlier-messages). Native inputs are the exact archived selected package bytes. Each ordinary alternative was reconstructed to the *original exact candidate hash* from that frozen comparison and revalidated for identical typed reports and attribution; it is not the original historical model JSON, which lacked those declarations. Same recipient capability/cache state for both candidates in each task.

| Source task / cache | Raw native/JSON | Separate gzip native/JSON | Grouped gzip native/JSON |
|---|---:|---:|---:|
| Source boundaries / cold | 7,673 / 8,308 | 2,112 / 1,991 | 2,033 / 1,913 |
| Source boundaries / manifest only | 4,129 / 4,764 | 1,810 / 1,641 | 1,670 / 1,497 |
| Source boundaries / warm | 2,605 / 4,951 | 1,472 / 1,742 | 1,237 / 1,602 |
| Proof diagnostics / cold | 7,786 / 8,456 | 2,115 / 1,988 | 2,037 / 1,906 |
| Proof diagnostics / manifest only | 4,150 / 4,820 | 1,814 / 1,647 | 1,670 / 1,502 |
| Proof diagnostics / warm | 2,557 / 5,007 | 1,458 / 1,748 | 1,223 / 1,600 |
| Witness and proof / cold | 7,881 / 8,525 | 2,148 / 2,021 | 2,070 / 1,942 |
| Witness and proof / manifest only | 4,229 / 4,873 | 1,849 / 1,674 | 1,704 / 1,526 |
| Witness and proof / warm | 2,624 / 5,060 | 1,496 / 1,773 | 1,263 / 1,628 |

Raw native was smaller in all nine cases; after gzip ordinary JSON wins all six cold/manifest-only cases, while native wins all three warm cases under both treatments. The sum of nine separate-message gzip totals is 16,274 native versus 16,225 JSON; grouped totals 14,907 versus 15,116. These sums aggregate different measured cache scenarios, not a sequential deployment traffic forecast. No universal compressed winner or model-token result follows. The selector still measures raw bytes only; compressed channel integration and runtime costs were not tested.

## Reproduce the public data-plane and byte measurements

Use an exact checkout of NOEMA at the merged selector revision `6d314340362d377c63efc010a9fc3c3d49ee0049` and a separate exact checkout of the linked Library revision `7cf1ae2b60ef8ba96c0974d560eb96f2ab73eab4`. No model account or API is used. From the NOEMA repository root, set an absolute path to the Library's archived source folder:

```sh
export SOURCE=/absolute/path/to/LibraryOfAlexandriAI/experiments/noema-cnf-bridge
export OUT=$(mktemp -d)
python - <<'PY'
import json, os
from pathlib import Path
src, out = Path(os.environ['SOURCE']), Path(os.environ['OUT'])
cap = {'profile':'NOEMA-CNF-CARRIER-CAPABILITIES/0.1',
       'recipient_id':'Peer','installed_contexts':[]}
for name, carriers in [('adaptive',['NOEMA-CNF-BOUND-REPORTS/0.1','NOEMA-ROW-BUNDLE/0.1']),
                       ('named',['NOEMA-CNF-BOUND-REPORTS/0.1'])]:
    value = {**cap,'supported_carriers':carriers}
    (out / (name+'.cap')).write_text(json.dumps(value,sort_keys=True,separators=(',',':'))+'\n')
(out / 'compact.json').write_text(json.dumps(json.loads((src/'bound.json').read_bytes()),sort_keys=True,separators=(',',':')))
PY
for mode in adaptive named; do
  python experiments/cnf-carrier-selector-01/carrier_selector_cli.py select --emit-package \
    --capabilities-file "$OUT/$mode.cap" --manifest-file "$SOURCE/manifest.json" \
    --prior-file "$SOURCE/prior.sx" --schema-file "$SOURCE/schema.sx" \
    --row-file "$SOURCE/wire.sx" --bound-json-file "$OUT/compact.json" > "$OUT/$mode.delivery"
  python experiments/cnf-carrier-selector-01/carrier_selector_cli.py receive \
    --capabilities-file "$OUT/$mode.cap" < "$OUT/$mode.delivery" > "$OUT/$mode.received.json"
done
python experiments/cnf-report-contract-01/report_cli.py bound-json \
  --manifest-file "$SOURCE/manifest.json" < "$OUT/compact.json" > "$OUT/direct-named.json"
python experiments/cnf-report-contract-01/report_cli.py native \
  --manifest-file "$SOURCE/manifest.json" --prior-file "$SOURCE/prior.sx" \
  --schema-file "$SOURCE/schema.sx" < "$SOURCE/wire.sx" > "$OUT/direct-native.json"
python - <<'PY'
import gzip, json, os, struct
from pathlib import Path
src,out=Path(os.environ['SOURCE']),Path(os.environ['OUT'])
expected=json.loads((src/'normalized-expected.json').read_bytes())
for mode in ('adaptive','named'):
    assert json.loads((out/(mode+'.received.json')).read_bytes())['contract_result']==expected
for mode in ('direct-native','direct-named'):
    assert json.loads((out/(mode+'.json')).read_bytes())==expected
cases={'adaptive':[out/'adaptive.cap',out/'adaptive.delivery'],
       'named':[out/'named.cap',out/'named.delivery'],
       'direct-native':[src/'manifest.json',src/'prior.sx',src/'schema.sx',src/'wire.sx'],
       'direct-named':[src/'manifest.json',out/'compact.json']}
for name,files in cases.items():
    parts=[f.read_bytes() for f in files]
    zipped=[gzip.compress(b,compresslevel=9,mtime=0) for b in parts]
    assert [gzip.decompress(b) for b in zipped]==parts
    group=struct.pack('>I',len(parts))+b''.join(struct.pack('>Q',len(b))+b for b in parts)
    zgroup=gzip.compress(group,compresslevel=9,mtime=0)
    assert gzip.decompress(zgroup)==group
    print(name,sum(map(len,parts)),sum(map(len,zipped)),len(zgroup))
PY
```

This abbreviated reproduction checks the exact full typed result and raw/compressed byte counts. The actual audited run additionally compared all three exact raw report bodies via the existing recorded-report contract, checked all 21 archive pins, re-enumerated the four Boolean assignments per source, and froze/checked the common deterministic view and answer. Gzip output bytes may depend on the runtime implementation; record the actual Python/zlib versions when repeating. Nothing here sends a model prompt or changes the evidence archive.

## Use the smallest sufficient interface

1. If both endpoints already agree on the typed contract and the local channel supplies separate exact files, compare required context plus payload under the real channel framing and compression without adding unnecessary envelope framing. Use the existing [direct report contract CLI](../cnf-report-contract-01/README.md).
2. If exact declared recipient capability, raw cache binding and delivery framing are needed, use the [shortest verified carrier selector](README.md). For uncompressed transmission, select the shortest supported valid equivalent carrier. If the real channel compresses, measure that channel and choose ordinary JSON when it is smaller; do not assume the raw selector optimizes compressed costs.
3. Keep the complete validated typed result locally and expose only a sufficient, explicit decision view to a model when the task needs judgment. If the task is fully deterministic, execute the rule directly; do not pay to prompt a model to copy or calculate known fields.

The result supports a practical efficiency policy for bounded verified report coordination. It does not show general NOEMA language superiority over ordinary JSON or natural English. Previous measured model-application losses are unchanged.
