# Fresh-to-familiar coordination diagnostic: corrected setup (0.2)

The wire protocol is still NOEMA-COORD/0.3. This is a new frozen experimental setup, not a codec change. It follows the [original diagnostic](../heldout/README.md), keeping its scoring logic unchanged and supplying the missing algorithm literals and a less ambiguous English response boundary. It adds a dependency/authorization case and retains two previously undispatched synthetic cases.

## Why the first setup failed

The first screen used one case (`build`) and three actual isolated internal receivers. All three initial responses used `sha1`, which is not the documented literal `git-sha1`; the first setup had omitted that enum from all legends. The English response also repeated the hello and prefixed its reply. Each received the exact preregistered format retry with no corrective hint; all retries again failed. No second turn was dispatched and the 18-slot matrix is incomplete.

| Format | Valid first reply | Valid retry | Full application bytes (first + retry) |
| --- | ---: | ---: | ---: |
| SX | 0/1 | 0/1 | 3458 |
| Positional JSON | 0/1 | 0/1 | 3493 |
| Controlled English | 0/1 | 0/1 | 3717 |

This is a **shared setup omission**, not evidence that any representation is semantically inferior. The first freeze and adverse outcome remain preserved; no replacement was counted as a success. The new screen has a separately generated manifest and no post-response prompt or alias edits.

## What was measured in the corrected screen

The three cases (scope, ambiguity, dependency) are synthetic and use fictional source references and digests. Nine distinct fresh internal receiver sessions were dispatched with the frozen legends and actual first request, followed by one actual update to the **same** receiver per session. No gold, scoring feedback, tools or network access were requested in the receivers' tasks; there were no retries or explicit plaintext fallbacks. Each of the 18 responses was captured from the actual relay, not synthesized or replaced. Prompt and response lengths are generated application-level UTF-8 bytes; response text was manually archived from the agent relay. Provider wrappers, cached inputs, model settings and token counts are not independently available.

| Representation | Structurally valid turns | Exact critical typed fields | Actual application bytes, both turns | Secondary semantic review* | Secondary complete two-turn chains* |
| --- | ---: | ---: | ---: | ---: | ---: |
| SX | 6/6 | 6/6 | 13,655 | 6/6 | 3/3 |
| Positional JSON | 6/6 | 6/6 | 14,045 | 5/6 | 2/3 |
| Controlled English | 6/6 | 6/6 | 14,238 | 6/6 | 3/3 |

*The frozen lexical alias rubric left **all 18** turns unresolved because valid paraphrases were not covered. The primary frozen comparison therefore remains ineligible; no aliases were edited to force success. Two fresh context-isolated internal reviewers independently evaluated normalized limitations and blockers in the same shuffled format-blinded packet, using the existing semantic criteria and accepting equivalent, split/merged wording. They agreed on all 18 decisions: 17 accepted, one rejected. The one rejected response represented A as actively disputing B's number, although the fictional source records only two conflicting claims, not a deliberate dispute. That semantic nuance is the reason for the rejection; all typed fields were preserved. The reviewers were told to scrutinize that particular ambiguity, making the secondary review diagnostic rather than fully preregistered. They were not distinct verified providers, and their independence is limited to separate internal contexts.

Within this tiny observed sample, SX used 390 bytes (2.78%) less than positional JSON and 583 bytes (4.09%) less than controlled English, with both reviewers accepting its six replies. These are counts of the supplied application messages, not model tokens, inference time, transport costs, statistical significance, scientific truth, independent-provider validation or general NOEMA superiority. That single JSON attribution failure does not establish a causal format effect.

The semantic contract remains free text for attribution, correction, clarification, negation and uncertainty inside limitation/blocker clauses. Thus even a structurally valid "complete" frame can express an unsupported assertion. A key next implementation milestone is **typed, versioned discourse attribution and correction**, with positive and adversarial examples that cannot silently turn "conflicting claims" into an invented dispute event. Include explicit scope, support/provenance and supersession semantics; do not revise the frozen 0.3 codec in place.

## Reproduce

From repository root:

```sh
python experiments/coordination-03/handoff_benchmark_v02.py manifest
python experiments/coordination-03/handoff_benchmark_v02.py prompt dependency sx 1
python experiments/coordination-03/handoff_benchmark_v02.py prompt dependency sx 2
PYTHONPATH=. python -m unittest discover -s experiments/coordination-03 -p test_handoff_benchmark_v02.py -v
python experiments/coordination-03/handoff_benchmark_v02.py score responses.json
```

The manifest checksums include the immutable base scorer, revised wrapper, case file and all 18 generated prompts. Use the same response archive schema as 0.1. The raw internal dialogue and review records are retained privately, with scorer output and prompt hashes for reproduction; only aggregate observations, fictional case fixtures and test tooling are published here.

### Post-freeze independent code review and separate audit

The independent review reproduced nine focused tests and both original manifest files. It identified missing transitive hashes (codec/renderer), incomplete-run slot accounting, unenforced application-level clause delimiters, and ambiguous policy for a second turn after a terminal invalid first response. The frozen scorer's JSON whitespace permissiveness is intentional; the application-level reply rule is audited separately.

The new non-mutating auditor records every slot even in an incomplete run, actual retry and explicitly labeled fallback usage, separate native syntax vs application line/delimiter compliance, final critical-field and alias status, and a distinct primary-semantic eligibility flag. It identifies a follow-up after a terminal malformed first reply as a protocol deviation, retaining rather than discarding observations. It never rewrites the original scores. The new dependency manifest retrospectively binds the exact imported codec, renderer, original scorer/wrapper, fixtures and manifests, plus the auditor; it is not falsely described as part of the pretrial freeze. No original prompt, alias rubric or scorer bytes changed.

```sh
python experiments/coordination-03/handoff_audit.py manifest
python experiments/coordination-03/handoff_audit.py audit v1 responses-v1.json
python experiments/coordination-03/handoff_audit.py audit v2 responses-v2.json
PYTHONPATH=. python -m unittest discover -s experiments/coordination-03 -p test_handoff_audit.py -v
```

Auditing the actual private archives produced v1: 3 primary slots, 6 attempts, 3 retries, 10,668 application bytes, no final valid reply; v2: 18 slots, 18 attempts, zero retries, 41,938 application bytes, 18 final valid and critical-field-exact, 18 alias-unresolved. Neither is eligible for primary semantic comparison. Neither observed set had an explicit plaintext fallback or application-level delimiter/line/follow-up violation. The secondary reviewer judgments above remain deliberately separate. These checks are retrospective, not a new experiment.
