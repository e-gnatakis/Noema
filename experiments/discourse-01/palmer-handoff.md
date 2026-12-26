# Actual cross-project NOEMA–LibraryOfAlexandriAI handoff

This bounded example uses NOEMA in an actual internal agent exchange rather than a synthetic transcript rewrite. The assigned artifact is the [public Palmer research packet](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/examples/research_packets/palmer.json), pinned at Library commit `1efe8a604721ebebbf52550a5b05a233077bb992` (SHA-256 `3c69208b6bccae510ce8b732b79f50104259196b9c156a8156db28b5455dfeaa`, Git blob `5f01923a57cb98a1e362dc3e440c69754f390a17`, 128,318 original bytes). The task is narrowly scoped to **literal path membership metadata**: count entries in the top-level `artifacts` array with path exactly `data/palmer-penguins/penguins_raw.csv`, together with the total number of entries. It does not evaluate the contents of that embedded measurement source or any scientific result.

The task, public source pin, exact prompt, explicit task contract, local evidence manifest and verification code were frozen before dispatch. The numerical answer was not included. One fresh internal receiver inspected its assigned local copy and supplied the requested two-record native SX append. Its exact original reply was durably retained before scoring. No retry or external model was used. One open/access/close sequence was recorded on the assigned public file path; this does not authenticate the actor or prove isolation from other files.

| Independent stage | Actual receiver outcome |
|---|---|
| Structural NOEMA discourse decode | valid |
| Exact explicit task contract | valid |
| Unique new claim binding | valid |
| Pinned local evidence comparison | MATCH, computed **1/18** |
| Full Python receipt replay | exact consistency |
| Independent JS decoder | exact normalized records and ledger state equal to Python |
| Independent JS receipt consumer | integrity-consistent, recorded MATCH preserved |

The metric is raw-source artifact path matches among packet artifact entries. One of eighteen paths matches, and all eighteen path identifiers are unique. This is not an all-pass dependency, not eighteen experiments or discoveries, and not scientific approval. The JavaScript decoder is a separate implementation of the bounded SX and ledger grammar; the separate receipt consumer checks integrity and recorded consistency, not SX replay or recomputation of the evidence count. No stage established source authenticity, raw measurement replication, scientific truth, canonical promotion or authorization.

A distinct deliberate negative control changes only the reported numerator to 2 while preserving the original total, source, task and scoped metric. It remains structurally and contract-valid. The independent evidence comparison correctly returns MISMATCH (computed 1 versus reported 2); Python replay reproduces that negative verdict, and independent JS receipt integrity preserves MISMATCH. The false count was not an actual receiver reply or retry.

Actual application prompt + reply used 1,269 + 270 = 1,539 UTF-8 bytes. The separately assigned packet is 128,318 bytes. We did not measure provider tokens, tool payload serialization, network cost or savings versus other encodings. This is one internal coordination example, not a general model/language quality result.

An independent auditor verified the exact private preregistration, nine embedded verifier source files, raw reply and score Git blobs, public source pin and literal count, full Python rebuild/replay, both independent JavaScript stages, separate false control and path-only access events. Git history confirms freeze → raw → score ordering, not authenticated receiver identity. Raw internal application text remains private.
