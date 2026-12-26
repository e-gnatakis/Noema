# Multiparty grammar distribution and reuse — actual public-artifact inspection

**Completed bounded internal experiment, not production protocol installation.** The version-pinned independent gold, scorer and dynamic request templates were committed before any receiver trial. The freeze SHA-256 is `6bd335938e5b2eaa8e53c1eeed2a71c2b29ad7649df7d661135d030cd7144247`. Exact dynamic prompts (including prior actual outputs) were committed before dispatch, and actual replies before scoring. The typed discourse codec was unchanged.

## Task and treatment

A three-party coordinator/inspector/checker exchange used pinned actual public LibraryOfAlexandriAI registry metadata ([commit](https://github.com/e-gnatakis/LibraryOfAlexandriAI/tree/1d01487343a118a2e93f8718cb27c72a3330fb97/registry)). Four alternating artifact inspections were performed by two fresh internal receiver sessions per arm, with each receiver taking two turns and receiving the prior **actual native records**. The coordinator preserved the full preceding transcript. Independent gold, calculated from exact Git blobs, was 7/7 candidate discoveries, 29/29 relations whose endpoints exist in the entity registry, zero canonical verification records, and 7/7 linked claim entities. Logical dependency states reflect only these recorded metadata checks: graph-link and claim-link prerequisites met, canonical-evidence prerequisite unmet. No authority or scientific proof was established.

Six arms used three matched representations and two grammar-distribution treatments:

- **Repeated distribution:** the same task-specific grammar and common rules accompany each of four tasks.
- **Session reuse:** the same grammar is sent in advance once to each receiver, each acknowledges READY, and subsequent two tasks per receiver refer to that earlier session grammar without repeating it. Both grammar messages and READY replies are counted. The underlying receiver session continues; this is conversational reuse, **not** authenticated installation, provider-side caching, a vocabulary service, or model adaptation.

Both treatments use same-agent follow-ups, equal task definitions and the same independent gold, without normalization shortcuts or omitted distribution overhead. All formats used constrained record grammars, including compact positional JSON and controlled English, not unrestricted prose. Setup/legend lengths are part of the treatment. Tools read assigned pinned artifact copies, not external links.

## Observed application bytes and correctness

| Format | Distribution | Exact tasks | Exact 4-turn chain | Setup + READY | Task prompts | Task replies | Total UTF-8 bytes |
|---|---|---:|---:|---:|---:|---:|---:|
| SX | Repeat | 4/4 | 1/1 | 0 | 8,517 | 1,219 | 9,736 |
| Positional JSON | Repeat | 4/4 | 1/1 | 0 | 9,105 | 1,431 | 10,536 |
| Controlled English | Repeat | 4/4 | 1/1 | 0 | 8,963 | 1,339 | 10,302 |
| SX | Reuse | 4/4 | 1/1 | 2,276 | 4,537 | 1,219 | 8,032 |
| Positional JSON | Reuse | 4/4 | 1/1 | 2,414 | 4,849 | 1,431 | 8,694 |
| Controlled English | Reuse | 4/4 | 1/1 | 2,420 | 4,695 | 1,339 | 8,454 |

24/24 valid and exact tasks, 6/6 complete chains, 6/6 grammar acknowledgments and no retries. Within each format the four actual task replies matched literally between the two treatments. Including full setup overhead, reuse reduced the measured application bytes **17.50% SX, 17.48% JSON, 17.94% English**. Thus reuse helped every format, and is not a uniquely NOEMA benefit. In this experiment SX used 7.59% fewer bytes than JSON and 5.49% fewer than English for repeated distribution; 7.61% and 4.99% fewer respectively with session reuse.

These are captured application UTF-8 message lengths, not actual network transport, hidden context, model tokens, latency or provider cost. Tool command/result serialization bytes were not measured. Assignment file sizes totaled 131,382 bytes per arm (788,292 across 36 separately assigned copies); these are sizes of the assigned data, not bytes actually read or transferred into the models.

## Verification and limits

An independent internal reviewer fetched the exact frozen archive, raw prompts, responses, scorer output and bounded file-access log. All 64 Git blob identifiers and five embedded source hashes matched. The frozen template generation, 30 actual dynamic prompts including prior replies and setup, and complete frozen score reproduced exactly. The reviewer independently checked 36/36 assigned fixture hashes and the four actual metadata calculations. A mutated valid response denying versus affirming canonical-record presence changed the prerequisite state and failed exact semantic comparison; that negative control was not counted as an actual receiver trial.

The local access watcher observed all 36 assigned unique public artifact paths with 52 OPEN, 52 ACCESS and 52 CLOSE_NOWRITE events. There were two watcher starts because the cloud environment restarted between completed repeat-arm tasks and the installed-arm tasks; the originally observed log persisted, no task was dispatched during the interruption. The watcher observed path events only, without authenticated process/receiver attribution or actual byte counts. No external model or provider-level identity, token or timing measurements were obtained.

Only one small four-turn chain per arm was tested; the source was a static pinned registry, tasks are prescribed, and all formats achieved a ceiling. The measured reuse benefit is practical, but general semantic superiority is not established. Next, evaluate unanticipated contradictory and partial evidence where a receiver must recognize discrepancy, scope mismatch or unsupported claim, asking for clarification rather than merely copying structured records. Compare correctness before byte cost and preserve failures. Raw application evidence and frozen gold remain private.
