# Independent Review Prompt — B11 Semantic Contract v0.2 Resolution Draft

**Review mode:** Read-only, source-level technical review.  
**Repository:** `e-gnatakis/Noema`  
**Target branch:** `research/b11-oracle-resolution-v0.1`  
**Review the exact PR head commit supplied with this request. Do not silently substitute a newer branch head.**

## Objective

Independently assess whether `experiments/validation/B11-SEMANTIC-CONFORMANCE-CONTRACT-v0.2-DRAFT.md` resolves the defects identified in the prior review of PR #19, and whether it is sufficiently precise to become the sole B11 semantic target-binding contract after acceptance.

This is a specification review only. Do not edit files, commit, merge, approve, or execute code. Do not request or disclose hidden chain-of-thought, private prompts, private memory, or internal reasoning. Give concise reasons, evidence, counterexamples and proposed corrections.

## Required source inspection

Read the complete target draft and compare it with the exact-commit versions of:

- `experiments/validation/B11-SEMANTIC-CONFORMANCE-ORACLE-v0.1.md`
- `experiments/validation/B11-CANDIDATE-SEMANTICS-v0.1.md`
- `experiments/validation/B11-CANDIDATE-ABC-NORMALIZATION-SPEC-v0.1.md`
- Candidate A, B and C registries and fixtures
- `validate_b11_candidates.py` and relevant tests

Clearly distinguish files fully inspected, partially inspected, and not inspected. Do not claim tests were run unless you actually ran them.

## Eight mandatory resolution checks

1. **Status-attribution roles:** Is the common record `StatusAttribution(A,S7,M7,"disputed")` unambiguous? Are A's binary edge plus required S7 fields, B's four-role predicate, and C's typed node sufficient and exactly projectable? Are JSON pointers/field paths precise enough?
2. **G6 versus T7:** Does the contract make it impossible to conflate G6 with a T7 reading while allowing `magnitude_only` to refer to O2's magnitude aspect? Identify any remaining loophole.
3. **D7 selection:** Is it explicit that `status_condition(S7,pending_on,E2)` cannot select `unresolved_pending_data` or otherwise resolve D7?
4. **M7 context versus target scope:** Does `occurs_in_context(M7,O2)` avoid asserting that both T7 readings have O2 as their complete semantic scope?
5. **Version authority:** Is the no-dual-source rule clear, including what happens before acceptance and how v0.1 is marked superseded only after acceptance?
6. **Correction semantics:** Are A/B/C mappings coherent? Is the event/context identity explicit? Is the sequential-correction rule deterministic and testable? Are valid correction-only historical events preserved?
7. **Duplicate magnitude fact:** Does the canonical G6 representation avoid double-counting `qualifies` and `magnitude_unresolved`? Is the compatibility-alias rule implementable?
8. **U ownership:** Is U clearly a reference index of the T7/D7 sets owned by M7/S7, rather than a second independent source of alternatives?

## Twelve counterexample checks

For each of the 12 cases in §9, report:
- whether the negative mutation is precisely defined;
- whether the stated positive control is valid;
- whether the contract gives a deterministic projection/rejection rule;
- any missing schema field, registry signature, type, or semantic operation.

Pay particular attention to #2 (co-presence and multiple explicit targets), #6 (sequential corrections), and #11: verify that MAG2 is a stable typed MeasurementAspect distinct from G6, that the magnitude_only reading targets MAG2, and that the validator can reject any G6 alias/target/child mutation without rejecting the legal reading.

## Candidate-specific and migration checks

- A: Are holder/label fields explicit, typed, and independently validated?
- B: Is the four-role predicate signature exact, with no active three-role overload?
- C: Is the `Measurement` type registered and distinct from `AlternativeTarget`?
- Does the migration table requirement identify every registry/spec/fixture change needed?
- Does the contract avoid claiming that current fixtures or registries already conform?
- Are structural, reference and semantic validation clearly separated?

## Required verdicts

Give four independent verdicts:

1. **Specification readiness:** READY / READY WITH REQUIRED CORRECTIONS / NOT READY.
2. **Semantic validator readiness:** READY / NOT READY.
3. **Independent encoding readiness:** READY / NOT READY.
4. **Blind reconstruction readiness:** READY / NOT READY.

Also provide:
- the three most serious remaining defects, if any;
- exact section/paragraph references;
- the smallest next revision needed;
- whether v0.2 can safely become the sole B11 target-binding authority after those corrections.

Do not choose Candidate A, B or C. Do not infer cross-model fidelity or candidate superiority from structural conformance.
