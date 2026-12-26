# Task contract versus independently checked evidence

**Question.** Does an explicit task contract guard against semantic errors without becoming an oracle for computed evidence?

One frozen internal diagnostic compares three representations of the same deliberately corrupted append. The source is a pinned public scientific metadata registry, copied unchanged into three identical-size local fixtures. The synthetic candidate contains an incorrect source URL, an evidence reference to the wrong source, an incorrect dependency target, and a false numerical count. It is structurally valid. A separate task-only contract author received the task instructions but not the candidate, count or expected answer. Their initial contract had unsupported selector names/types; the documented grammar was clarified and a corrected contract frozen before any receiver trial. Both author attempts were retained.

A separate internal inspector calculated the expected count from the pinned public file. Before dispatch, the exact task-only contract, scorer, fixtures, packets, and expected result were frozen. Three fresh same-model internal receivers, one per representation, received the same explicit feedback and were each instructed to independently inspect only the assigned public file. No numerical answer was supplied in the task or neutral feedback, and no retry was performed.

## Results

| Representation | Structural validity | Contract validity | Independent count exact | All fields exact | Prompt bytes | Reply bytes | Application bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| SX | 1/1 | 1/1 | 1/1 | 1/1 | 2,189 | 279 | 2,468 |
| Positional JSON | 1/1 | 1/1 | 1/1 | 1/1 | 2,286 | 325 | 2,611 |
| Controlled English | 1/1 | 1/1 | 1/1 | 1/1 | 2,290 | 308 | 2,598 |

The checker found **three explicit contract violations** but did not detect the false count. A deliberately incomplete repair correcting only the explicit constraints passed the contract while retaining the false count. In contrast, the three actual receivers each returned the independently correct numerical value and exact required fields, including corrected provenance and dependency. The contract still reports `truth_verified=false` and `authorization_established=false` on all three accepted responses. The separate offline comparison to a frozen, computed value establishes bounded source-count fidelity, not correctness of the scientific claims described in the registry.

All three assigned paths showed one open/access/close event sequence during the trial, one per representation. This is path-level observation only, not authenticated process attribution. Each assigned source copy was 43,610 bytes (130,830 aggregate assigned file bytes). File bytes and event counts are not tool payload size or provider token usage.

Complete application prompt plus reply bytes include instructions, grammar, synthetic candidate and identical neutral feedback. SX used 5.48% fewer bytes than positional JSON and 5.00% fewer than controlled English on this single task. There was no quality difference. We did not compare unstructured natural English, independent providers, cost, network transport, hidden model state or tokenization. The experiment is small, intentionally seeded and not a general language superiority claim.

## Implication

Keep the structural codec, the explicit task contract and independent evidence validation separate. A real verification layer must inspect or replay pinned evidence, not promote the task contract to a truth oracle. The earlier unprompted quality diagnostic and its error remain unchanged; this follow-up is not a retest of that result.

Independent replay verified the private frozen source with 10 embedded file hashes and all three exact regenerated prompt hashes, the Git-pinned public file and all three assigned copies, all three raw response Git blobs and byte-identical fresh scoring. The independently recomputed numerical gold and the intentionally false numeric negative control agreed with the registered results. The shared workspace was not a security sandbox isolating fixture access, so the recorded paths cannot exclude contamination; the fresh agent session setup is an orchestration fact, not a cryptographically authenticated identity claim.
