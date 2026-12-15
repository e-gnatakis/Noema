# Independent Review Prompt — B11 Semantic Contract v0.3.2

**Review target:** The exact head commit of the draft PR titled “research: reconstruct B11 canonical semantics v0.3.2” in `e-gnatakis/Noema`. Resolve the PR head SHA at the start of review, record it, and inspect only that commit. If the branch advances, remain pinned to the recorded SHA.

**Primary artifacts:**
1. `experiments/validation/B11-SEMANTIC-CONFORMANCE-CONTRACT-v0.3.2-WORKING-DRAFT.md`
2. `experiments/validation/B11-V0.3.2-INDEPENDENT-REVIEW-BLOCKER-REGISTER.md`
3. `experiments/validation/B11-V0.3.2-LEGACY-ABC-MIGRATION-AUDIT.md`
4. `experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md`

**Legacy source baseline:** commit `deab20df6d1ddbf1f42557cf5a96dfcf52c5b901`, branch `hardening/b11-closed-schemas-v0.1`; inspect the exact A/B/C fixtures and registries listed in the migration audit.

## Objective

Perform an adversarial semantic and implementability review of v0.3.2. Determine whether the canonical model is internally consistent, source-grounded, complete for the declared B11 scope, and capable of supporting deterministic A/B/C projections without inventing or erasing meaning.

Do not run tests unless executable fixtures and a validator actually exist. Do not treat prose review as runtime evidence.

## Critical review questions

1. **Identity and propositions:** Does the model correctly distinguish ClaimVersion, Proposition, Observation, Export, Qualification, and Evidence? In particular, is P2 distinct from O2, and does the mapping preserve the legacy B distinction between `r_claim2` and `r_obs2`?
2. **Correction and adoption:** Is C's proposal at t3 distinct from A's acceptance/adoption at t4? Are the initial current version, update tuple, adoption turn, correction reference, and retained history all explicit and mutually consistent?
3. **Positive facts:** Are report, non-endorsement, self-reported non-inspection, verification-not-established, open causal question, and historical retention represented as positive facts? Can any be omitted while a fixture still passes?
4. **Four unresolved alternatives:** Are all four preserved separately and accurately: other-run scope, disputed-vs-unresolved status, Turn-8 current referent, and Turn-7 measurement target? Are the proposed S3 and CR8 payloads faithful to the source dialogue and both annotations?
5. **SC7:** Is there one canonical four-role term with SC7 identity, and do the proposed A/B/C carrier descriptions preserve it exactly?
6. **Closed shapes:** Are MAG2, BMS7, T7/D7 reading records, selection hosts, versions, correction/update records, and canonical fact records fully closed? Are null and absence distinguished?
7. **Reference integrity:** Does every ID resolve to exactly one object of the declared type? Are ID namespaces and source-turn order deterministic?
8. **Candidate fairness:** Do the proposed A/B/C schemas preserve each representation family without flattening its structure or granting one candidate special semantic shortcuts?
9. **Migration:** Does the migration audit accurately describe every relevant legacy object and relation? Are any mappings unsafe, lossy, or invented?
10. **Coverage:** Does the proposed canonical model omit any source fact or uncertainty that the benchmark claims to test?

## Required output

A. Exact commit SHA, files inspected, files unavailable, and review limitations.

B. Verdict: ACCEPTABLE FOR IMPLEMENTATION REVIEW / REVISE AND RESUBMIT / NOT COMPARABLE YET.

C. Critical, high, medium, and low findings. Each finding must identify the exact section and give a concrete counterexample or source-level evidence.

D. A source-fidelity table covering all four unresolved alternatives and all positive distinctions listed in question 3.

E. A projection-equivalence table for SC7, status attribution, current-use update, history, and the four alternative sets across A/B/C. Mark unspecified mappings as blockers rather than filling them in.

F. A list of semantic decisions that cannot be derived from the source packet and therefore require explicit human/benchmark-owner confirmation.

G. Separate decisions for:
- canonical-model readiness;
- A/B/C schema readiness;
- migration readiness;
- validator implementation readiness;
- blind reconstruction readiness.

## Review discipline

- Do not silently import definitions from v0.1, v0.2, v0.3, or v0.3.1.
- Do not infer identity from co-presence, similar labels, or matching prose.
- Do not equate non-endorsement with denial, unverified with false, open causality with non-causation, or supersession with deletion.
- Do not merge proposition and observation referents for convenience.
- Do not select Candidate A, B, or C.
- Do not request hidden chain-of-thought, private prompts, private memory, or unpublished internal state.
- Distinguish source-grounded facts, annotation-level judgments, design proposals, and unresolved questions.
- Be willing to reject the draft if any candidate projection cannot be defined without inventing source semantics.
