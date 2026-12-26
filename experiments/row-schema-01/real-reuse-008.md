# Real008: actual reusable typed-row handoff

**Status:** Bounded internal experiment and independent artifact audit; not a provider benchmark, token measurement, language ratification or proof of general superiority.

## Question

The previous [Real007 result](../discourse-05/real-natural-007.md) found equal fidelity with ordinary JSON and unrestricted natural English, but a much larger full native payload. An [offline typed-row projection](README.md) reduced raw wire substantially while estimating a hypothetical reuse benefit. Real008 tested actual reuse across **three distinct tasks** rather than assuming a free preinstalled schema or comparing a warm native arm against cold baselines.

## Source and setup

The tasks used nine existing public [AXIOM propositional resolution examples](https://github.com/e-gnatakis/AXIOM/tree/6ca11167393fe84235fe2476d69704e01b4cdd9d/examples/resolution):

- Source boundary cases: empty clause, empty CNF, tautology.
- Proof diagnostics: forward reference, nonempty conclusion, wrong orientation.
- Witness and proof cases: false assignment, tautological resolution, unit contradiction.

All nine exact report bytes were regenerated from pinned public assertion/evidence/schema inputs before participant execution. The intended evidence boundary is the recorded verifier report: accepted proof of the stated CNF UNSAT assertion, rejected assertion via checked satisfying assignment, or inconclusive evidence establishing neither. An invalid attempted proof or assignment is not a refutation. No participant was given authority or asked to independently prove the mathematics.

One initially fresh internal sender and receiver per representation retained the same installed task instructions for the three tasks:

- Native NOEMA-ROW-BUNDLE/0.1 with a fixed 644-byte explicit row schema, prior and schema hashes, and exact scoped native metadata.
- Ordinary named-field JSON with the same reusable semantic checklist, no forced serialization/minification.
- Concise natural English with the same checklist and unrestricted organization.

The one-time installation packets and actual acknowledgments are counted. The common task required 17 exact source-report fields, including identity/pins, Boolean values, nullable proof/witness objects and operation counts. Each receiver returned the same requested JSON answer shape adding a bounded disposition (18 fields per report). Independent expected answers, task templates, schema and scoring were frozen before the first participant reply. Actual source report paths/digests were supplied only to senders; receivers received the unchanged sender reply. Native task packets also carry explicit prior scope/source URLs and hashes required by the native codec. That extra metadata and corresponding cost are part of the treatment, not assumed for natural baselines.

## Actual results

| Representation | Exact receiving fields | Strictly exact receiving objects | Raw sender replies (sum) | Installation incl. acknowledgments | Three recurring tasks | Full application bytes |
|---|---:|---:|---:|---:|---:|---:|
| Native typed rows | 162/162 | 3/3 | 3,970 | 11,297 | 28,647 | 39,944 |
| Ordinary JSON | 162/162 | 3/3 | 7,431 | 6,147 | 27,031 | 33,178 |
| Natural English | 153/162 | 0/3 | 4,643 | 6,137 | 21,189 | 27,326 |

Native and JSON receiving answers were byte-identical for each task. All three native sender bundles independently decoded to 153/153 requested source fields with exact expected native metadata, without repair or syntax fallback.

English senders used the correct case names as natural headings. Their receiver consistently omitted only the three `claim_id` keys per task, while all other fields and bounded dispositions remained correct. The common installed instructions explicitly told receivers not to guess values from case names. A human reader could reasonably interpret those headings as claim IDs, but the receiving objects did not contain the required fields. This is one recurring protocol-specific ambiguity/omission pattern with the same participants, not nine statistically independent errors. No feedback, retry or repair occurred.

The native raw reply was smaller than either comparator, but **native again lost on total size**: 20.39% larger than ordinary JSON and 46.18% larger than natural English, even with actual schema reuse. With setup excluded, native recurring payload was still 5.98% larger than ordinary JSON. Smaller English outputs are not a quality-equivalent win against the fully correct outputs here; ordinary JSON matched the native task-quality result while requiring fewer application bytes.

| Task | Native full recurring bytes | JSON | English |
|---|---:|---:|---:|
| Source boundaries | 9,406 | 8,938 | 7,230 |
| Proof diagnostics | 9,511 | 8,975 | 6,752 |
| Witness and proof | 9,730 | 9,118 | 7,207 |

Complete observed application accounting includes packet text, wrappers, the actual sender reply, the unchanged reply included in the receiving packet, and the receiving answer. Both English installation participants emitted an additional identical READY acknowledgment, which contributes 10 extra bytes to its actual installation total; these were not extra trial replies. The total measured application payload across all arms was 100,448 bytes. The separately assigned distinct report inputs totaled 8,208 bytes per arm (24,624 across all three); a file-level observer saw 54 each open/access/close events over 29 monitored paths, on the nine report files only. This is not process identity, filesystem isolation, proof of no other access, or a token/tool-engine transfer measurement.

## Independent audit and limits

The reviewer independently checked the complete retained first-reply and packet archive, unchanged prefreeze source/scoring artifacts, exact 20 pinned input/evidence/schema files and all nine raw report replays, seven stable native codec dependencies, canonical native expansion, source fields and exact receiving objects. All exact sizes were recomputed. A separate source-gold author independently inspected the bounded source CNFs and evidence while preserving inconclusive recorded outcomes even when independent enumeration could classify a formula.

The actual experiment involved one internal model-family setup, three tasks and one participant pair per format, reused across tasks. It is not a representative sample of providers, a blind external replication, or an isolation guarantee. The case names are descriptive in all arms. The native prior carries additional explicitly declared scope and evidence metadata; its cost is counted, but only the common receiving fields were scored equally. No hidden thought, model token count, provider pricing, scientific truth or permission is inferred.

**Next design question:** the recurrent missing identity and the native trial's need to express null and nested proof/witness values through task-specific atom conventions suggest an explicit typed report contract. Required identity, closed typed field schema and exact source bindings can be deterministically checked across both native and ordinary JSON projections, and against natural-language-derived answers. The contract is not expected to become truth by syntax alone.
