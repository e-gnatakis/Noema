# Independent Review Prompt — B11 Semantic Conformance Contract v0.3

**Repository:** `e-gnatakis/Noema`
**Target file:** `experiments/validation/B11-SEMANTIC-CONFORMANCE-CONTRACT-v0.3-DRAFT.md`
**Review mode:** Read-only, source-level specification review.
**Exact commit:** The PR handoff must provide the final head SHA. Review only that SHA; do not silently substitute a later branch head.

## Objective

Determine whether v0.3 resolves the remaining defects from the PR #20 review and is sufficiently precise to become the sole B11 target-binding authority after explicit acceptance.

Do not edit, commit, merge, approve, or execute code. Do not request or disclose hidden chain-of-thought, private prompts, private memory, or internal reasoning. Give concise reasons, exact section references, counterexamples, and implementable corrections. Distinguish files fully inspected, partially inspected, and not inspected. Do not claim tests were run.

## Required inspection

Read the complete v0.3 draft and compare it with:
- PR #20 v0.2 draft at its exact reviewed head;
- v0.1 semantic oracle and candidate semantics;
- normalization specification;
- A/B/C registries and fixtures;
- validator and existing tests.

## Four previous high/medium defects

1. **Positive target for broader reading (§3):** Does `broader_measurement_status` now have a positive, typed `target_ref=BMS7`? Is BMS7 clearly an unresolved scope descriptor rather than a concrete measurement/result/evidence object? Are its type and required/forbidden fields sufficient for deterministic validation?
2. **MAG2 value/evidence prohibition (§2.1, §8, §11):** Is MAG2 explicitly only an aspect descriptor, with no numeric value, estimate, result, testimony, evidence payload or verification status? Can a validator reject these fields without rejecting the legal magnitude-only target?
3. **StatusCondition projection (§5.1):** Are A's node/edge/field encoding, B's exact three-role predicate, and C's typed node/reference unambiguous and single-source? Are duplicate authoritative encodings prevented?
4. **Correction context and ordering (§9):** Is `target_context_id=B11:correction-context-1` sufficiently defined? Is the state transition deterministic when an earlier correction proposed a replacement but never made it current? Does every later event's `old_version_ref` have to equal the actual current version?
5. **Closed forbidden entailments (§10):** Are the five forbidden projected facts and the tests for counterexamples 7, 8 and 10 closed, explicit and testable? Are positive controls sufficient?

## Additional consistency checks

- Does BMS7 preserve the broader reading without inventing a real-world referent?
- Are MAG2, G6 and BMS7 pairwise distinct in identity and type?
- Does the contract preserve Turn-6 magnitude uncertainty separately from Turn-7 target ambiguity?
- Does status_condition pending_on E2 leave D7 unresolved?
- Does `occurs_in_context(M7,O2)` avoid forcing both T7 readings to have identical scope?
- Are T7/D7 ownership and U reference indexing coherent?
- Are correction event, proposed replacement and current-use update distinct for A/B/C?
- Is `ResolveReference(selection="unresolved")` governed by the explicit selection field?
- Are candidate-specific schemas and exact registry migrations implementable without guessing?
- Does the contract avoid claiming that existing registries, fixtures, validators or tests already conform?

- Are the four alternative-reading IDs fixed, unique, and consistently mapped to their labels/targets? Are T7 and D7 explicitly unresolved with null selected-reading fields?
- Are the T7/D7 reading records assigned exact stable IDs rather than relying on array position or implicit labels?

## Required verdicts

Provide four independent verdicts:
1. **Specification readiness:** READY / READY WITH REQUIRED CORRECTIONS / NOT READY.
2. **Semantic validator readiness:** READY / NOT READY.
3. **Independent encoding readiness:** READY / NOT READY.
4. **Blind reconstruction readiness:** READY / NOT READY.

Also provide:
- the three most serious remaining defects, if any;
- exact section references and minimal correction for each;
- whether v0.3 can safely become the sole B11 target-binding authority after acceptance;
- whether any clause invents a semantic commitment not warranted by the B11 dialogue.

Do not choose Candidate A, B or C. Do not infer cross-model fidelity, general NOEMA capability, or candidate superiority from specification or structural conformance.
