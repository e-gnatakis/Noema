# Held-out real handoff 015: six different tasks, stronger shared defaults

Unlike [014](../real-warm-handoff-014/README.md), this exercise does not simply extend a payload pattern until it wins. An independent linguist selected six disjoint genuine public **archived evidence tasks** (two narrow scoped reported facts each), and froze exact source pins, task terms and an oracle digest before recipients saw any messages. The complete [preregistration](PREREGISTRATION.md) and [task manifest](task.json) were frozen in commit `03fa94cb841511ca9bc6501203b81b8e6a75f733`; exact [carrier messages](messages.json) were frozen in separate commit `b822334aa501bd389beb3269ba14bb23e6274716` (SHA-256 `ede622d9730aae4264340944d8bbcff7c87f4cd2e7b8c2d9259e6ad7cfc4ebe6`). The source task has 12 literal scoped facts; no cloned repetitions just to reach break-even. "Held-out" means not reused as payload from the previous trial, not a claim about model training-data exclusion.

The six source scopes are native Longley adjacent-rounding certificate, selected Pearson normal association, Palmer flipper sample, CODATA display rounding, CNF invented resolvent, and affine unique-case control. These are actual archived reports from real computational verification/replay processes; some mathematical inputs are synthetic controls, not additional empirical experiments. For example, a **valid certificate** can establish rejection of a claim, candidate intake can differ from a later successful replay, and a native inconclusive result does not imply the separate independent enumeration failed. These messages preserve each reported fact and exact evidence reference; they do not establish whole-paper truth, source authentication or fresh scientific execution. The sender read all six exact source bodies once (57,922 bytes, accounted separately, verified raw SHA-256); the recipients did not read the sources.

## Matched treatment and honest baselines

Three actual recipient branches were launched fresh without inherited conversation history, each seeing only its own exact setup and six separate follow-up batch messages. Same source/scope aliases, shared subject when applicable, task and output schema. Setup contains common invariant metadata for all arms (speaker sender, fact statement, scope dimension evidence-task, mode reported, certainty certain). Named compact JSON factors actor, scope, evidence and shared subject per batch; concise controlled English uses the same shared context without verbose field repetition. The existing native grammar still requires explicit repeated fields. No language/codec change or artificial padding. Actual existing native decoder and encoder roundtripped 24 records (12 facts, 6 scope, 6 source), and both other carriers were separately parsed into the same exact closed projection of all twelve claims.

The coordinator actually sent the setup and then all six batches irrespective of the interim cost result. Every recipient replied `ACK READY` and returned two exact claims per batch, preserving identity/order and full URL. All 36/36 actual recipient records matched the sender projection. After all captures, the linguist independently re-fetched all six exact source reports, reproduced the withheld [oracle](oracle.json) SHA-256 `05d96a44efc16d885361b7178d4724b47a9109a416953cecfb5146a26ff7436d`, and separately parsed all sender carriers and raw replies: 36/36 sender and 36/36 recipient facts matched, 18/18 exact recipient batches, unique IDs and complete scoped evidence references. This grades reported archival facts only. No recipient tools, external models, retries or fallback reported. The actual visible raw replies are preserved verbatim in [`responses.json`](responses.json), SHA-256 `ceeb61310c6585a4a93731622d3c202b3d3e190d9f7f629327b2346d1bdec36a`.

Important: native and JSON recipients returned identical compact JSON text; the English-arm recipient returned semantically identical but **pretty-printed JSON**. Pretty formatting met the preregistered raw-JSON response requirement. We did not retry just to alter this observed output. Do not treat the English-arm response formatting as an efficiency property of English input or the NOEMA language.

## Actual observed traffic

Each value is exact **visible UTF-8 bytes / pinned offline tokenizer proxy tokens**. Actual full traffic includes setup + exact ACK + all six batch requests + actual replies including all pretty JSON whitespace. No retries or fallback occurred. All phase component hashes/costs, cumulative totals after each batch, and quality records are in [`results.json`](results.json).

| Actual phase | Native | Strong named JSON | Concise controlled English |
|---|---:|---:|---:|
| Setup + ACK | 2,963 / 778 | 2,799 / 747 | 2,801 / 747 |
| Batch 1 + reply | 1,122 / 339 | 1,106 / 336 | 1,157 / 379 |
| Cold through first reply | 4,085 / 1,117 | 3,905 / 1,083 | 3,958 / 1,126 |
| Warm batch 2 + reply | 1,178 / 331 | 1,195 / 341 | 1,237 / 379 |
| Warm batch 3 + reply | 1,192 / 353 | 1,209 / 361 | 1,251 / 401 |
| Warm batch 4 + reply | 1,112 / 321 | 1,129 / 329 | 1,171 / 369 |
| Warm batch 5 + reply | 1,132 / 332 | 1,118 / 335 | 1,169 / 376 |
| Warm batch 6 + reply | 1,118 / 317 | 1,096 / 315 | 1,147 / 358 |
| **Full actual six batches** | **9,817 / 2,771** | **9,652 / 2,764** | **9,933 / 3,009** |

Native wins a few warm marginals against strong JSON but **never crosses cumulative break-even** over these six genuine distinct tasks. It costs 1.71% more bytes and 0.25% more proxy tokens than JSON overall. The English arm's complete *observed* text cost is larger than native because the actual valid response was pretty-printed; its input text was actually much smaller.

## Separate input and output-format sensitivity (not a new trial)

| Cost accounting | Native | Strong named JSON | Concise controlled English |
|---|---:|---:|---:|
| Actual sent/setup messages only | 4,711 / 1,253 | 4,546 / 1,246 | **3,849 / 1,047** |
| Actual complete exchange | 9,817 / 2,771 | **9,652 / 2,764** | 9,933 / 3,009 |
| Counterfactual complete traffic if all actual equivalent replies used common compact JSON | 9,817 / 2,771 | 9,652 / 2,764 | **8,955 / 2,565** |

The separate [`sensitivity.json`](sensitivity.json) uses the already observed semantically equivalent raw replies, decoded and rendered to an identical compact JSON result per batch, retaining actual setup/ACK/request texts. It is an offline **counterfactual** normalization, not an observed additional agent execution and does not replace the raw evidence. Native/JSON already used exactly that compact representation. English pretty output contributes 978 extra bytes and 444 proxy tokens relative to this normalized output. The native sender uses 3.63% more bytes / 0.56% more proxy tokens than JSON, and 22.40% more bytes / 19.68% more proxy tokens than English. Relative to the matched compact-output sensitivity native costs 9.63% more bytes and 8.03% more proxy tokens than English. The English language itself did not become worse because one recipient chose whitespace.

**Decision:** This stronger, larger workflow does not support a native efficiency win. Reject extending a repeated workload merely to force break-even. Retain the useful semantic/reference validators; choose the smallest sufficient representation per workload and explicit task fidelity, even if it is ordinary JSON or natural/controlled English. Further experiments should address genuine semantic/coordination benefit or measured cost reduction, not vanity syntax or selectively padded competitors.

## Reproduction and limits

The tokenizer proxy used the pinned `tiktoken 0.12.0` wheel and `o200k_base` vocabulary (official-host artifact SHA-256 pins `edde1ec9…` and `446a9538…`), counted ordinary tokens separately per exact message, required exact byte roundtrip and observed zero network attempts during measurement. These are **not actual billed tokens** or measured provider cache behavior. Warm means actual reuse of explicit recipient application setup, not an authenticated provider cache or observed platform history traffic. We cannot inspect hidden context, wrapper/transport tokens, timing, actual model identity/billing or provider independence. Six distinct tasks and three internal recipient branches provide bounded evidence only, not statistical/general superiority. Shared sender acquisition bytes are separately recorded, not charged repeatedly or mistaken for actual network framing.

Byte replay (standard Python 3.12+; CI uses no model or network dependency):

```sh
python -m unittest discover -s experiments/real-warm-heldout-015 -v
python experiments/real-warm-heldout-015/measure.py --responses experiments/real-warm-heldout-015/responses.json
python experiments/real-warm-heldout-015/sensitivity.py --responses experiments/real-warm-heldout-015/responses.json
```

Rebuild frozen packets from exact saved public reports in task-manifest order (source report files are linked, not redistributed):

```sh
python experiments/real-warm-heldout-015/build_packets.py SOURCE1.json SOURCE2.json SOURCE3.json SOURCE4.json SOURCE5.json SOURCE6.json rebuilt-messages.json
cmp rebuilt-messages.json experiments/real-warm-heldout-015/messages.json
```

Reproduce the exact offline tokenizer report with the artifact layout documented by [the prior tokenizer methodology](../cnf-carrier-selector-01/tokenizer-proxy-012.md):

```sh
python experiments/real-warm-heldout-015/measure.py --responses experiments/real-warm-heldout-015/responses.json --tokenizer TOKENIZER_ARTIFACT_DIRECTORY > rebuilt-results.json
cmp rebuilt-results.json experiments/real-warm-heldout-015/results.json
python experiments/real-warm-heldout-015/sensitivity.py --responses experiments/real-warm-heldout-015/responses.json --tokenizer TOKENIZER_ARTIFACT_DIRECTORY > rebuilt-sensitivity.json
cmp rebuilt-sensitivity.json experiments/real-warm-heldout-015/sensitivity.json
```

Replay is deterministic and does not recreate the actual live recipient execution. The original captured text and public-source pin checks are retained, not replaced by normalized output or synthetic replies.
