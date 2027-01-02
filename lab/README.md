# NOEMA Lab 01

From the repository root run `python lab/build.py` and open NOEMA-Lab.html in a modern browser. It works offline. Follow a fictional claim through conflict and correction, paste a wire transcript or select a receiver profile. Export includes normalized data and ledger state. The Greek interface is an inspection aid. It uses the JavaScript decoder only. No Python verification, model call, source retrieval or identity check takes place. For full verification use the [CLI](../tools/TOOLKIT.md).

The build uses the pinned decoding sections from five Toolkit 0.2.0 modules with browser byte counts. Run `python lab/test_decoder.py` with Node installed for 251 comparisons. The optional Chrome test uses Playwright and checks the same cases plus mobile and desktop overflow, rejection, stale output clearing, correction, download contents and network requests. It is not a real-device or human usability study.

## Size study 01

Run `python lab/compare.py` on Python 3.12. [Observed totals](results.json) are for 73 accepted profile-specific conformance cases, including related examples. Each minified JSON payload must reconstruct identical native bytes with the same encoder. The abbreviated object keys use a corpus-derived sorted dictionary shared across messages. Adding that dictionary once costs 697 bytes. This favors the abbreviated control and assumes the receiving implementation already knows the mapping procedure. No extra transport framing, model prompts or shared implementation costs are included for any arm.

| Encoding | UTF-8 bytes | Separate gzip streams |
|---|---:|---:|
| Native | 34,482 | 16,816 |
| Minified JSON | 82,930 | 27,977 |
| Abbreviated JSON, warm | 64,046 | 23,399 |

Native was smaller than the warm abbreviated control on 73/73 cases before compression. Compressed ordinary JSON was smaller in aggregate than uncompressed native. Compression results depend on runtime and library. Use matched compression when comparing formats. No token, cost, accuracy, semantic superiority or statistical generalization follows. These are existing examples selected for conformance, not a held-out workload.

## Rights

On merge Efstathios Ignatakis offers his original software and interface in this initial lab revision, including the generated HTML, under [Apache-2.0](../LICENSES/Apache-2.0.txt). The embedded modified decoder sections retain the toolkit's Apache-2.0 terms. Original guide prose in this revision is [CC BY 4.0](../LICENSES/CC-BY-4.0.txt), attribution Efstathios Ignatakis, NOEMA Lab 01, https://github.com/e-gnatakis/Noema. No expansion to research fixtures or external material. The CLI distribution remains unchanged.
