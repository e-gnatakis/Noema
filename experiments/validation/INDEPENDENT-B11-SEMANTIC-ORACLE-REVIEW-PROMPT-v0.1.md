# Independent Review Prompt — B11 Semantic Conformance Oracle v0.1

**Review target:** `experiments/validation/B11-SEMANTIC-CONFORMANCE-ORACLE-v0.1.md` at the exact PR head commit supplied with this request.  
**Role:** Independent semantic and implementation-readiness reviewer.  
**Do not modify the repository. Do not approve the proposal merely because it was produced after your earlier review.**

## Objective

Determine whether the proposed oracle resolves the semantic target mismatch you identified in PR #18 and whether it is precise enough to implement as candidate-specific semantic validators for B11.

The proposal is intentionally B11-specific. Do not judge it as a universal ontology or complete graph/DRT/AST semantics.

## Required review method

1. Read the complete oracle and compare it with:
   - `B11-CANDIDATE-SEMANTICS-v0.1.md`;
   - `B11-CANDIDATE-ABC-NORMALIZATION-SPEC-v0.1.md`;
   - A, B and C registries;
   - A, B and C fixtures;
   - `validate_b11_candidates.py` and `test_b11_candidate_abc.py`.
2. Verify every claimed mismatch against the actual files at the supplied commit. Distinguish confirmed findings from assumptions.
3. Reconstruct the intended semantic graph for O2, E2, G6, M7, T7, S7 and D7. State each relationship and its source/attribution status.
4. Assess whether the proposed Measurement entity avoids conflating:
   - Turn 6 unresolved magnitude;
   - Turn 7 measurement-target ambiguity;
   - Turn 7 attributed "disputed" status and its two readings.
5. Check whether the candidate-specific obligations are expressible without forcing graph, DRS and AST structures to become isomorphic.
6. Review the correction/current-use distinction. Determine whether the consistency rule is sufficient to prevent conflicting active replacements without collapsing historical correction and current claim update.
7. For each of the twelve counterexamples, state:
   - whether it is valid;
   - whether the oracle states the required rejection unambiguously;
   - what fixture mutation or positive control would test it.
8. Check for circularity, underspecified roles, accidental entailments, hidden truth assumptions, and any newly introduced ambiguity.
9. Identify any normalization/registry alignment issue the proposal missed. Do not simply repeat stale issues if the current source already resolves them.
10. Give a clear verdict: **ACCEPT FOR IMPLEMENTATION**, **ACCEPT WITH REQUIRED CORRECTIONS**, or **REJECT / REDESIGN**.

## Independence and evidence rules

- Do not claim tests were run unless you actually executed them. Read-only inspection is not test execution.
- Cite exact paths and, where possible, line numbers or JSON pointers.
- Do not infer objective telemetry or ground truth; B11 supplies none.
- Do not request hidden chain-of-thought, private prompts, internal state, or private memory. A concise rationale, examples and testable counterexamples are sufficient.
- Do not choose a winning candidate.
- If access to any file fails, mark that item NOT ASSESSED rather than guessing.

## Required output

1. Review metadata: exact commit SHA, files inspected, files unavailable, whether execution occurred.
2. Verdict.
3. Confirmed strengths.
4. Confirmed defects and severity.
5. A semantic relationship table for O2/E2/G6/M7/T7/S7/D7.
6. A twelve-row counterexample assessment.
7. Candidate-specific implementation notes for A, B and C.
8. Normalization/registry consistency findings.
9. Minimum corrections required before implementation.
10. Explicit readiness decision for semantic implementation and blind reconstruction (separate decisions).

A recommendation to proceed must be based on the oracle's precision, not on schedule or agreement with the maintainer.
