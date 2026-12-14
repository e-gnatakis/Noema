# Independent NOEMA B11 Semantic Interpretation Review — Prompt v0.1

You are an independent technical reviewer of a proposed semantic interpretation contract for NOEMA's B11 representation experiment.

## Target artifacts

Review the exact branch `research/b11-semantics-v0.1` and its current head commit. Do not review only the PR description.

Primary document:
- `experiments/validation/B11-CANDIDATE-SEMANTICS-v0.1.md`

Normative structural inputs:
- `experiments/validation/B11-CANDIDATE-ABC-NORMALIZATION-SPEC-v0.1.md`
- `experiments/validation/b11-candidate-a-relation-registry-v0.1.json`
- `experiments/validation/b11-candidate-b-predicate-registry-v0.1.json`
- `experiments/validation/b11-candidate-c-type-registry-v0.1.json`
- `experiments/validation/candidate-a-graph.json`
- `experiments/validation/candidate-b-drs.json`
- `experiments/validation/candidate-c-ast.json`
- `experiments/validation/validate_b11_candidates.py`
- `experiments/validation/test_b11_candidate_abc.py`
- `experiments/validation/B11-CLOSED-SCHEMA-HARDENING-REPORT-v0.1.md`

Background:
- Public B11 four-candidate packet v0.3 on main:
  `experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md`

## Review rules

1. Pin and report the exact full commit SHA inspected.
2. Inspect the complete semantic proposal, registries, normalization contract and all three fixtures. If any file cannot be accessed, identify it and do not infer its contents.
3. Distinguish verified source facts, reviewer interpretations, defects, and open questions.
4. Do not claim to have executed tests unless you actually executed them. Distinguish source inspection from execution.
5. Do not request or infer hidden chain-of-thought, private prompts, internal activations, private memory or unpublished work. Concise explanations, counterexamples and reproducible evidence are sufficient.
6. Do not select a candidate or infer superiority from structural differences.
7. Do not silently resolve any of the four B11 ambiguities.
8. Treat the current semantics as a B11-scoped proposal, not a complete DRT, graph logic, AST calculus or universal NOEMA semantics.

## Required review

### A. Source alignment
For each relation, predicate and AST constructor referenced in the semantic proposal, verify that it exists in the corresponding registry and is used consistently with the actual fixture and normalization contract. Identify missing, renamed, overloaded or mis-typed constructs.

### B. Semantic precision
For each proposed interpretation rule, determine whether it is:
- sufficiently precise for two independent implementers;
- merely descriptive English;
- underspecified about speaker, attribution, commitment, evidence, current state or history;
- inconsistent with another rule.

Supply minimal counterexamples for ambiguous rules.

### C. Candidate-specific adequacy
- Candidate A: directionality, edge interpretation, graph non-closure, correction and current-use semantics, provenance, alternative records.
- Candidate B: update inheritance, accessibility, predicate argument roles, update order, commitment effects, current/history separation, scope limitations.
- Candidate C: constructor denotations, typed references, recursive children, cross-reference identity, cycle policy, alternatives and commitment holders.

### D. Cross-candidate conformance
Assess whether the proposed common discourse-state abstraction is neutral enough to compare A/B/C without imposing one candidate's representation model. Identify any semantic dimensions lost by the abstraction.

Check all four mandatory ambiguity alternatives:
1. `alt_disputed_status`: `unresolved_pending_data` vs `actively_contested`.
2. `alt_other_run_coverage`: `other_runs_checked` vs `other_run_results_not_established`.
3. `alt_current_claim_scope`: observation + measurement qualification vs the same plus the open causal question.
4. `alt_measurement_target`: `magnitude_only` vs `broader_measurement_status`.

Also verify the distinct Turn 6 fact: incomplete run-2 export leaves the magnitude unresolved. Do not conflate this with Turn 7's measurement-target ambiguity.

### E. Semantic conformance tests
Propose at least ten tests that are structurally valid but semantically wrong. Each must specify:
- source fixture mutation;
- expected semantic state;
- incorrect interpretation to reject;
- whether the test is candidate-specific or cross-candidate.

Prioritize attribution, non-endorsement, verification, correction, scope, causality, magnitude, history/current references and alternative preservation.

### F. Verdict
Give separate verdicts for:
1. semantic precision of the proposal;
2. alignment with current source artifacts;
3. readiness to implement semantic conformance tests;
4. readiness for independent encoding;
5. readiness for blind reconstruction.

Do not conflate structural validation, semantic interpretation, independent encoding and blind reconstruction.

## Output format

1. Executive verdict.
2. Exact commit and files inspected.
3. Confirmed strengths.
4. Findings with severity, exact artifact/section, rationale and proposed correction.
5. Four-ambiguity audit.
6. Candidate A/B/C semantic adequacy.
7. At least ten semantic counterexample tests.
8. Cross-candidate conformance assessment.
9. Readiness decision and prioritized next steps.

Be candid. If source access is incomplete, say so plainly and limit the verdict accordingly.
