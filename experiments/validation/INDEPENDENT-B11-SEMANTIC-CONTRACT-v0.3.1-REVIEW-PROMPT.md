# Independent Review Prompt — B11 Contract v0.3.1

Review the exact file `experiments/validation/B11-SEMANTIC-CONFORMANCE-CONTRACT-v0.3.1-RESOLUTION-DRAFT.md` at the exact PR head commit. Do not review the earlier v0.3 revision as if it were current.

Repository: https://github.com/e-gnatakis/Noema

## Context

NOEMA is an AI-native communication language for heterogeneous artificial systems. This is a narrow B11 research contract, not a ratified NOEMA standard. The review must distinguish structural/projection validation from empirical semantic fidelity.

## Review objectives

Independently verify whether the five blockers raised against v0.3 were actually resolved:

1. **Initial current state (§9.2):** Is InitialCurrent mandatory, unique per tracked participant/context pair, explicitly initialized, and used to derive each event's old_version_ref? Is the B11 initial value grounded in the source case? Is the distinction between correcting speaker and tracked-current participant unambiguous?
2. **Ownership (§7):** Is BMS7 assigned unambiguously to M while MAG2/G6 remain in G? Are ownership and reference indexing consistent?
3. **Closed BMS7 schema (§3, §11):** Are all fields listed exactly, unknown properties rejected, and the distinction between identity/type fields and descriptor fields clear?
4. **Forbidden-fact checks (§10, §13):** Does the contract define only a deterministic explicit projected-fact check, rather than pretending to implement unrestricted entailment? Are expected outcomes and report semantics honest?
5. **SC7 and selection references (§5.1, §11.B–C):** Is SC7's stable identity preserved in all three candidate projections, including Candidate B's DRS predicate? Is status_condition_ref defined for C? Are selection_state and selected_reading used consistently, with legacy selection prohibited?
6. **Closed-shape/count consistency:** Does BMS7 have exactly five total fields (id, type, and three descriptor fields) everywhere? Are all fourteen acceptance counterexamples internally consistent and complete?

## Additional consistency audit

- Verify the fourteenth counterexample for Candidate B's explicit SC7 identity and the exact BMS7 five-field count.

- Search the entire artifact for leftover clauses that contradict the five resolutions.
- Check every candidate A/B/C projection against the canonical projection and the migration inventory in `B11-V0.3.1-CANDIDATE-MIGRATION-MAP-DRAFT.md`.
- Check whether §12's migration requirement and §14's readiness gates are still coherent with the revised scope.
- Identify any new ambiguity introduced by the fixes.
- Do not silently fill gaps with assumptions.

## Required response

A. Verdict: ready for independent implementation review / conditionally ready / not ready.

B. For each of the five original blockers: resolved, partially resolved, or unresolved, with exact section and counterexample.

C. New blocking defects, if any.

D. Non-blocking improvements.

E. Whether a canonical JSON projection can now be specified without inventing missing semantics.

F. Explicit statement of what your review does not establish.

Do not run or claim tests unless you actually run them. Do not claim semantic fidelity, candidate superiority, or standard ratification from document review alone. Be adversarial and precise.