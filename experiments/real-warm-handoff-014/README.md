# Real agent handoff 014: shared source context and reuse

This experiment asks whether NOEMA actually saves communication when recipients keep the same context over more than one message. It uses two exact pinned **archived** public reports, not a fictional claim and not a new verification run:

- [AXIOM Longley replay report](https://github.com/e-gnatakis/AXIOM/blob/6bab8a86209f77a65c2bfa5748bfdebdbeb9f878/research/longley-replay/report.json), 1,294 bytes. The exact rounding candidate ending `296` passes; `297` fails. This archived report says its native AXIOM profile was not executed, not that that profile produced a negative verification.
- [Library paper inbox network-unavailable pilot](https://github.com/e-gnatakis/LibraryOfAlexandriAI/blob/9bd0f5557b88af16e949d6a71cd30785efdb48b1/examples/paper-inbox/actual-pilot-network-unavailable.json), 2,608 bytes. The archived OpenAlex query's total is unknown; zero returned records is not zero papers available.

The linguist independently chose the source-grounded four facts and fixed the evaluation oracle before sender preparation. Exact report body hashes are in [`messages.json`](messages.json). Sender fetched both bodies once (3,902 source bytes, shared across arms and accounted separately). [`build_packets.py`](build_packets.py) extracts the four explicit facts after checking the exact source SHA-256, creates the existing NOEMA-DISCOURSE/0.1 transcript and equivalent named compact JSON and controlled-English carriers. Sender projection equivalence is checked by independently parsing each supported message grammar locally; no codec changes.

## What was actually transmitted

A coordinator launched three fresh recipient branches without inherited conversation history, each receiving only one designated arm. Each recipient had one actual setup turn containing the same task, output schema, alias context and appropriate grammar instructions, answered `ACK READY`, then processed two disjoint actual follow-up batches in order. Setup and each batch message were sent as the exact frozen strings in `messages.json`. Each reply was captured verbatim as application text in [`responses.json`](responses.json). The coordinator reported no additional task content, tools, retry or fallback within those exchanges. This is a matched internal subagent experiment, not evidence of different foundation models, independent providers, authenticated runtime identities or statistically independent samples. Recipients did not access source reports; the sender did. The recipient reconstructs the scoped statements, not their underlying scientific truth. The controlled-English arm is deliberately structured, not unrestricted free prose.

The experiment sent identical semantic data per arm: two scopes/facts in each batch, prior source aliases retained throughout, same actor, exact scope target, predicate, subject, polarity, stance and full URL in the output. The compact JSON arm is ordinary named fields, not optimally factored positional JSON. Every arm handles shared source and scope identifiers and the same output requirement. Each response was byte-identical across arms: ACK 9 bytes, batch 1 reply 737, batch 2 reply 759; no retries or fallback. All four claim records per arm exactly matched the sender projection with their IDs and order, 12/12 total. The linguist also independently rederived the frozen [`oracle.json`](oracle.json) from exact pinned reports, SHA-256 `d861dd1de81c1fca47c3285877abff5250d86b0eaa729919a0feda78af13cab6`, matching the predeclared digest withheld during message preparation and execution. They separately parsed all three sender arms (12/12 exact source-bound facts) and every raw recipient batch (12/12 exact, unique claim IDs/closed shape/exact scoped refs). The independent rubric compares those exact archived facts, not current scientific truth or provider/source authentication. The historical field `3100` pilot is not a corrected provider query.

## Actual visible message costs

All cells include the exact visible outbound **and inbound** application messages, no omitted ACK or reply. The tokenizer proxy counts each message separately with `o200k_base` and exact byte roundtrip, tiktoken 0.12.0. The installed wheel and vocabulary, previously acquired from official release hosts, were checked against archive SHA-256 (`edde1ec9…`, `446a9538…`); no network attempts occurred during local tokenization. These are not provider-billed tokens or verified provider-prefix-cache savings.

| Actual phase | Native bytes / proxy tokens | Compact JSON | Controlled English |
|---|---:|---:|---:|
| Setup + ACK | 1,776 / 441 | 1,746 / 427 | 1,712 / 409 |
| Batch 1 + reply | 972 / 307 | 1,158 / 355 | 1,023 / 313 |
| **Cold through first reply** | **2,748 / 748** | **2,904 / 782** | **2,735 / 722** |
| **Observed warm second batch + reply** | **1,007 / 300** | **1,193 / 350** | **1,055 / 306** |
| **Full two-batch exchange** | **3,755 / 1,048** | **4,097 / 1,132** | **3,790 / 1,028** |

Native wins the observed warm second batch over both: 15.59% fewer bytes and 14.29% fewer proxy tokens than JSON; 4.55% fewer bytes and 1.96% fewer proxy tokens than English. Over the complete exchange it saves 8.35% of bytes and 7.42% of proxy tokens versus named JSON. Compared with English it saves only 0.92% of bytes and **costs 1.95% more proxy tokens**. Cold through first reply English is smaller than native in both metrics. If a sequence of future warm batches happened to repeat exactly the second-batch cost difference, native's 26-proxy-token cold deficit versus English would break even after five warm batches, six total. This is arithmetic extrapolation only; those extra batches did not run. The actual two-batch exchange did cross the byte break-even but not the token-proxy break-even.

"Warm" here means the second actual exchange used the first turn's explicit setup without resending the setup as a new application message. We cannot inspect or verify the platform's underlying prompt/history transmission or caching, role wrappers, routing metadata, measured latency, provider runtime tokens, costs or billing. The 3,902 shared source acquisition bytes are not dropped or charged repeatedly. We do not infer aggregate platform traffic or hidden system context. Other formats, optimized data schemas, longer conversations or other tasks may yield different results; this is exactly one four-fact problem and three recipient branches, not a generalized semantic or cost advantage.

## Reproduction

All exact visible application message strings and replies are included, with no private hidden context or authentication details. [`results.json`](results.json) contains component SHA-256, byte sizes, exact local tokenizer proxy counts, totals, quality results and limitations. Byte replay requires only Python 3.12+ standard library:

```sh
python -m unittest discover -s experiments/real-warm-handoff-014 -v
python experiments/real-warm-handoff-014/measure.py --responses experiments/real-warm-handoff-014/responses.json
```

The packet builder can rerender from saved copies of the two exact pinned public source bodies (the original report files are linked, not redistributed):

```sh
python experiments/real-warm-handoff-014/build_packets.py SOURCE_A.json SOURCE_B.json rebuilt-messages.json
cmp rebuilt-messages.json experiments/real-warm-handoff-014/messages.json
```

To reproduce the token proxy with the previously pinned local artifact layout (`site/`, `wheels/`, `cache/` and `verified-artifacts.json`; see [prior offline tokenizer methodology](../cnf-carrier-selector-01/tokenizer-proxy-012.md)):

```sh
python experiments/real-warm-handoff-014/measure.py --responses experiments/real-warm-handoff-014/responses.json --tokenizer TOKENIZER_ARTIFACT_DIRECTORY > rebuilt-results.json
cmp rebuilt-results.json experiments/real-warm-handoff-014/results.json
```

The default CI validates exact archive, projections, visible-byte accounting and negative controls offline, without an external model or tokenizer fetch. The historical actual recipient responses are observed, not regenerated by replay. Replaying a transcript is not re-invoking its original agents.
