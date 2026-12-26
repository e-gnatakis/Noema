# Archive tracker handoff 016: what the existing semantic gates prevent

This is a deterministic engineering utility experiment on a genuine, pinned public evidence transition. AXIOM's AnTT trusted-fixture design [#79](https://github.com/e-gnatakis/AXIOM/blob/102f7381d6017dd063a992376c17f22838dc1225/docs/ANTT_TRUSTED_FIXTURE_EXPERIMENT.md) and later research review [#80](https://github.com/e-gnatakis/AXIOM/blob/6bab8a86209f77a65c2bfa5748bfdebdbeb9f878/docs/RESEARCH_BASIS_2026-12-26.md) reported the experiment had not executed at their historical checkpoints. The actual first bounded trusted-fixture observation [#82](https://github.com/e-gnatakis/AXIOM/blob/749f210a8b9ae36bc9ee1f00357145f1fd723c92/research/antt-trusted-fixture/run-51921719426.json) records execution, a passed qualified positive theorem check and a negative slow-stage missing named declaration/incomplete inputs. The rejected negative source proof was **not independently checked** by that slow stage.

We construct a local Library-style candidate tracker-view handoff from those three actual archived reports: two historical NOT_RUN view entries with distinct sources, an explicitly designated update to the first, and the precise new report facts. Both historical documents remain true at their own checkpoints and untouched. This is not a real pre-existing Library registry change, a new AnTT proof run or correction of historical source documents. All source URLs, raw SHA-256, byte sizes and Git blobs are pinned in [task.json](task.json). The three actual report bodies were retrieved independently, checked against those exact pins and supplied to the executable archive-fidelity check (18,692 total bytes). The original body files are not redistributed.

## Frozen independent task and controls

The [specification](SPECIFICATION.md) and exact [task context/role contract](task.json) were frozen in commit `7c0e8c05a0891a245f7915d6b9d0e0ac1173ef30`. A dedicated linguist selected the actual public source scenario and independently froze 15 candidate cases (fixture SHA-256 `7aa695a6828c99b7eeafa49824a83ce220c42cd1dcb8900399a61060b4a449c7`); the detailed expected outcomes were withheld from implementation. The implementation was separately frozen at commit `2c9142532ea55d03f940851aaa9687bb082090ee` before the exact [author cases](author-cases.json) were revealed and executed. The expected fixture was not changed. The single historical wording `INVALID` maps to the explicit runner's `STRUCTURAL_INVALID` stage, preserving the original fixture digest.

We use the existing DISCOURSE/0.1 codec and unchanged role-reference contract /0.2. The same 15 syntactically representable appends are rendered in native wire, strict named JSON and explicit controlled English; every carrier is decoded into the same canonical native ledger with the same exact prior and task semantics. JSON rejects duplicate object names; the controlled-English adapter is only for the explicit bounded record shapes in this experiment, not arbitrary prose or new production syntax. Every strong baseline applies the identical structural, task-reference and archive-literal gates.

## Actual engineering gate results

All 15 expected stage/error objects and **complete resulting objects** matched exactly across the three carrier paths, including accepted downstream typed exports and refusal diagnostics. The comparison structural-only consumer executes the same structural parser and local typed export but omits task/archival gates. It is not the strong JSON or English baseline; all three validated carriers use all the rules.

| Per carrier, same 15 deliberately designed cases | Observed |
|---|---:|
| Structurally invalid (undefined old target) | 1 |
| Structurally admissible local candidates under structural-only comparison | 14 |
| Refused by existing role-reference contract | 8 |
| Additionally refused by literal source-fidelity gate after role match | 3 |
| **Deliberately wrong structurally admissible exports prevented** | **11** |
| Correct local candidate exports | 3 |
| Explicit corrected test resubmissions accepted (included in the three) | 1 |

The eight task refusals include wrong prior correction target, wrong evidence source, wrong correction evidence order, omitted evidence, wrong scope, duplicate same-role anchor, missing claim and an unrequested record. Each is valid ledger structure unless separately marked structural-invalid. The three archive refusals show why task roles alone are not truth or even complete source-report fidelity: an input can use the correct source, scope and predicate but incorrectly flip the literal archived polarity. All three of those deliberate cases passed the role contract and were stopped by the separate pinned archive-value check.

Concrete downstream difference: structural-only accepts `wrong-prior-target` and would export successor `c2 -> c3`, incorrectly marking historical c2 superseded while c1 stays active. The actual gate refuses the export with `REFERENCE_MISMATCH`, role `target_correction`, field `old`, observed `c2`, expected logical role `designated_old`. The correct candidate exports `c1 -> c3` and preserves c2. An explicitly corrected resubmission passes, as does a valid fresh-ID permutation. This is one controlled repair/resubmission test, not a human labor measurement or autonomous repair. The gate never mutates prior history, never guesses a target and emits **no downstream candidate export on refusal**.

The actual local typed export includes each claim's scope, actor, stance, literal fact, resolved source URLs and ledger state, plus correction edges and their ordered evidence URLs. [results.json](results.json) retains exact per-case expected/observed stages, errors, structural-only and gated export digest, all three full-result equality checks, accepted typed exports and the wrong-target structural-only counterexample. These are local candidate objects, not a canonical Library write. Source body tamper or absence fails at the separate archive gate. All source truth/authorization/canonical-promotion flags remain false.

**Conclusion:** Explicit task roles and archive checks give concrete engineering utility by preventing these eleven designed erroneous candidate exports. Ordinary named JSON and explicit controlled English with the same semantic checks prevent exactly the same errors and accept exactly the same correct exports. This is evidence for reusable validation independent of carrier, **not a unique NOEMA syntax advantage**. It is one constructed source-grounded handoff scenario with deliberately selected adversarial controls, not a statistical failure-rate estimate, actual production incidents or 45 independent scientific results. No model invocation, syntax change, token or text-byte efficiency claim, general AnTT soundness, source authentication or scientific proof claim. The actual second AnTT run is outside this exact first-observation scope.

## Execute and replay

Retrieve only the three pinned public archive source files from task.json as raw bytes into a directory named by environment variable `NOEMA_016_SOURCE_DIR`, files `e1`, `e2`, `e3`. The runner verifies every SHA-256 and exact length before interpreting any report field. This is required; unavailable source bodies do not silently produce a pass. No other external requests or model access are needed.

```sh
NOEMA_016_SOURCE_DIR=SOURCE_DIRECTORY python -m unittest discover -s experiments/antt-archive-handoff-016 -v
python experiments/antt-archive-handoff-016/run_cases.py --e1 SOURCE_DIRECTORY/e1 --e2 SOURCE_DIRECTORY/e2 --e3 SOURCE_DIRECTORY/e3 > rebuilt-results.json
cmp rebuilt-results.json experiments/antt-archive-handoff-016/results.json
```

The actual CLI accepts one append text in the declared arm, with source paths:
```sh
python experiments/antt-archive-handoff-016/handoff.py --arm native --e1 SOURCE_DIRECTORY/e1 --e2 SOURCE_DIRECTORY/e2 --e3 SOURCE_DIRECTORY/e3 < append.sx
```

Exit 0 only for a locally accepted handoff; 2 for refusal. The result always includes the attempted structural-only comparative export (if structurally valid) and the separate actual gated export (or null); consumers must use the latter only. The original role contract and grammar are unchanged. CI re-fetches exactly the pinned three public source files and runs the actual tests, refusing to substitute an unavailable or changed source.
