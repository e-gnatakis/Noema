# Independent Review Prompt — B11 Closed-Schema Hardening v0.1

## Review target (freeze this identity)

Repository: https://github.com/e-gnatakis/Noema  
Branch: `hardening/b11-closed-schemas-v0.1`  
Exact commit to review: `05376b3f84ad198ea0ca0db09041ff5ff5dee8d4`  
Pull request: https://github.com/e-gnatakis/Noema/pull/17  
Parent branch: `formalize/b11-schema-registry-v0.1`

Review only the exact commit above. If you cannot access it, stop and report the access limitation. Do not silently substitute the default branch, a later branch head, or an earlier commit. If the branch advances during your review, keep the review pinned to this commit and state that fact.

## Objective

Perform an independent technical audit of the B11 Candidate A, B and C closed-schema hardening. Determine whether the implementation and its versioned registries enforce the structural contract they claim to enforce, whether malformed input can bypass validation or crash the validator with uncontrolled exceptions, and whether the tests meaningfully cover those guarantees.

This is a review of a B11-specific experimental validation layer. It is not a request to choose a representation family or to establish universal semantics for AMR/UMR, DRT or typed ASTs.

## Required source material

Read the following files from the exact commit:

1. `experiments/validation/validate_b11_candidates.py`
2. `experiments/validation/test_b11_candidate_abc.py`
3. `experiments/validation/candidate-a-graph.json`
4. `experiments/validation/candidate-b-drs.json`
5. `experiments/validation/candidate-c-ast.json`
6. `experiments/validation/b11-candidate-a-relation-registry-v0.1.json`
7. `experiments/validation/b11-candidate-b-predicate-registry-v0.1.json`
8. `experiments/validation/b11-candidate-c-type-registry-v0.1.json`
9. `experiments/validation/B11-CLOSED-SCHEMA-HARDENING-REPORT-v0.1.md`
10. `experiments/validation/B11-CANDIDATE-ABC-ENCODER-PREFLIGHT-REVIEW-v0.1.md`
11. `experiments/validation/B11-CANDIDATE-ABC-NORMALIZATION-SPEC-v0.1.md` (use the actual repository path if its filename differs; report any unavailable file explicitly)
12. `.github/workflows/b11-validation.yml`

Also inspect the complete B11 source packet v0.3 to understand the four required ambiguity alternatives and the source-level distinctions that the normalized fixtures must preserve:
https://github.com/e-gnatakis/Noema/blob/main/experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md

Do not rely only on summaries or this prompt. Inspect the source code, fixtures, registries, tests and relevant source packet directly.

## Audit checklist

### A. Closed structural contracts
- Are top-level and nested object shapes exact?
- Are required and optional fields correctly distinguished?
- Are unknown fields rejected consistently?
- Are JSON value types checked without Python's bool-is-an-int pitfall?
- Can wrong container types, nulls, missing keys, malformed arrays, or wrong identifier types trigger raw KeyError, TypeError, IndexError, AttributeError or other uncontrolled exceptions?
- Are duplicate JSON keys and non-standard JSON constants rejected at every relevant load boundary?
- Are the schemas sufficiently explicit to be machine-checked, or are important constraints still implicit in procedural code?

### B. Candidate A relation registry and graph
- Is the registry itself validated for exact fields, unique IDs, valid endpoint kinds, direction, definitions and closed effect vocabulary?
- Does every fixture relation exist in the registry?
- Are source and target node kinds checked correctly for every edge?
- Are node attributes constrained to valid names and values?
- Can malformed node/edge/alternative data bypass checks or cause uncontrolled exceptions?
- Are the four B11 alternatives enforced by exact IDs, targets and permitted reading labels, rather than merely requiring any two readings?

### C. Candidate B predicate registry and DRS-like updates
- Is the referent-kind vocabulary explicit and closed?
- Are predicate IDs unique; arity equal to signature length; positions contiguous and unique; argument types valid; and referenced kinds declared?
- Is declared arity actually used by validation?
- Are literal types checked correctly, including booleans versus numbers and null?
- Are update IDs, order, parent chain, speaker identity and turn alignment enforced?
- Is referent accessibility checked consistently with the stated B11 profile?
- Are the exact four alternatives preserved?
- Can malformed referents, conditions, arguments, or registry entries bypass validation or crash it?

### D. Candidate C typed AST and type registry
- Does every constructor used by the fixture have exactly one registered type?
- Are type registry entries themselves validated, including unique type IDs, required/optional field disjointness, field-type coverage, valid field type names, child constraints, reference constraints and array-reference constraints?
- Are all constructor field values checked against declared types?
- Are child constructor constraints enforced for required and optional fields?
- Are reference namespaces checked (node, turn, participant)?
- Where target types are constrained, are they enforced for both scalar and array references?
- Are unconstrained references intentionally allowed, and is that limitation explicit?
- Are node IDs required and unique for all node-category constructors?
- Can wrong-but-existing references, wrong constructor shapes, or malformed AST structures pass?

### E. B11 semantic invariants and alternatives
- Are all four source ambiguities preserved with their correct targets and exact reading labels?
- Is Turn 6's unresolved reduction magnitude kept distinct from Turn 7's ambiguous "measurement" target?
- Is assertion/attribution distinguished from independent verification?
- Are non-endorsement, correction, scope changes, historical supersession, open causal questions and evidence incompleteness represented without accidental strengthening?
- Does any validator enforce a semantic claim that the source packet does not warrant?

### F. Tests and CI
- Do the tests actually exercise each claimed rejection path?
- Are there missing negative tests for malformed JSON, malformed registries, duplicate IDs, wrong types, nulls, invalid array entries, parent-chain edge cases, duplicate alternatives, collapsed alternatives, unknown fields and missing fields?
- Are there positive fixtures demonstrating optional fields absent and present?
- Does the workflow run the intended test file on Python 3.10, 3.11 and 3.12?
- Is the recorded CI evidence tied to the exact reviewed code commit? Distinguish code commit from later documentation-only commits.

## Method and fairness

- Treat Candidates A, B and C as distinct representation families. Do not force them into identical data models.
- Judge the actual code and exact fixtures, not the aspirational report.
- Distinguish a structural validator from a formal semantic specification.
- Do not infer semantic equivalence from schema validity or passing tests.
- Do not request hidden chain-of-thought, private prompts, private memory, or unpublished internal state. Explain findings with code locations, concrete counterexamples, minimal reproductions, and test evidence.
- Do not modify the repository.
- If a source file cannot be accessed, identify it and explain which conclusions are therefore limited.
- Separate confirmed defects from possible risks and design limitations.
- Prioritize findings by severity and provide a concrete remediation for each confirmed defect.

## Required report format

1. **Review identity and access:** exact commit reviewed, files inspected, files unavailable, tools/limitations.
2. **Executive verdict:** READY / CONDITIONALLY READY / NOT READY for the stated structural-hardening purpose, with concise reasons.
3. **Findings table:** severity, file and function/line, issue, reproducible evidence, impact, recommended fix.
4. **Candidate A audit:** confirmed strengths, defects, limitations.
5. **Candidate B audit:** confirmed strengths, defects, limitations.
6. **Candidate C audit:** confirmed strengths, defects, limitations.
7. **B11 source-fidelity audit:** address all four ambiguity alternatives and the source distinctions listed above.
8. **Test and CI audit:** exact test count/results and what remains untested.
9. **Semantic boundary:** what this implementation establishes and what it does not.
10. **Remediation plan:** ordered, minimal next changes.
11. **Blind reconstruction gate:** state explicitly whether blind cross-model reconstruction should remain blocked, and list the precise conditions for unblocking it.

Do not assign a winner to A, B or C. Do not claim that this review proves cross-model semantic fidelity. Be direct, evidence-led, and willing to report that a claim in the hardening report is overstated.
