# Independent Encoder Review Prompt — B11 Candidates A–C

You are conducting an independent technical review of the proposed normalized B11 Candidate A–C encodings. This is a review of specific experimental artifacts, not a judgment about entire representation families.

## Authoritative materials

Review the complete B11 source packet:
- https://github.com/e-gnatakis/Noema/blob/main/experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md

Review the current proposed normalization and validation work:
- Normalization contract: https://github.com/e-gnatakis/Noema/blob/review/b11-abc-encoder-preflight/experiments/validation/B11-CANDIDATE-ABC-NORMALIZATION-SPEC-v0.1.md
- Candidate A graph: https://github.com/e-gnatakis/Noema/blob/review/b11-abc-encoder-preflight/experiments/validation/candidate-a-graph.json
- Candidate B DRS: https://github.com/e-gnatakis/Noema/blob/review/b11-abc-encoder-preflight/experiments/validation/candidate-b-drs.json
- Candidate C AST: https://github.com/e-gnatakis/Noema/blob/review/b11-abc-encoder-preflight/experiments/validation/candidate-c-ast.json
- Validators: https://github.com/e-gnatakis/Noema/blob/review/b11-abc-encoder-preflight/experiments/validation/validate_b11_candidates.py
- Tests: https://github.com/e-gnatakis/Noema/blob/review/b11-abc-encoder-preflight/experiments/validation/test_b11_candidate_abc.py
- Maintainer preflight findings: https://github.com/e-gnatakis/Noema/blob/review/b11-abc-encoder-preflight/experiments/validation/B11-CANDIDATE-ABC-ENCODER-PREFLIGHT-REVIEW-v0.1.md

Inspect the actual files. Do not rely on summaries or assume that a passing CI run proves semantic correctness.

## Review objectives

### 1. Source fidelity
Compare each candidate directly with the source dialogue, both independent annotations, and the four unresolved readings in the packet.

Confirm that the representations preserve:
- who speaks, who is reported, and who endorses or does not endorse a claim;
- corrections, accepted corrections, historical retention, and supersession;
- run-2 scope and the removal of the earlier causal commitment;
- Turn 6's explicit unresolved magnitude due to the incomplete export;
- Turn 7's separate ambiguity about the target of "measurement";
- all four unresolved readings without selecting one;
- the distinction between participant assertions and independent verification.

Do not collapse Turn 6 magnitude uncertainty into Turn 7's separate measurement-target ambiguity.

### 2. Candidate A — graph
Inspect:
- identifier uniqueness and namespace handling;
- relation vocabulary and endpoint-kind rules;
- whether edge directions and meanings are coherent;
- whether each alternative targets the correct semantic object;
- whether evidence/provenance and commitment are represented consistently;
- whether any required semantics remain only in prose or are missing.

Try to construct malformed but superficially plausible graphs that the validator would incorrectly accept.

### 3. Candidate B — DRS-inspired
Inspect:
- update ordering, parent links, and accessibility;
- referent introduction and uniqueness;
- predicate arity and argument-type signatures;
- whether each predicate has a stable, non-overloaded meaning;
- whether conditions alter commitments or merely record attributed content;
- whether negation, pending status, and unresolved alternatives have precise semantics;
- whether the four alternative targets are correct.

Check every predicate used in the fixture against the validator's signature registry. Identify any fixture/contract/validator mismatch.

### 4. Candidate C — typed AST
Inspect:
- uniqueness and declaration of node IDs;
- all typed node, turn, and participant references;
- type compatibility of every reference, not only alternative targets;
- constructor-specific required fields and unknown-field handling;
- whether the AST preserves all four alternatives and the source dialogue's discourse relations;
- whether any nested or dotted-path references remain.

Try to construct malformed but superficially plausible ASTs that the validator would incorrectly accept.

### 5. Contract and test quality
Check that the written contract, fixtures, validators, and tests agree. Identify:
- requirements in the contract that are not implemented;
- validator behaviour not justified by the contract;
- missing positive, negative, boundary, and adversarial tests;
- false positives and false negatives;
- whether a canonical round-trip model is defined;
- whether the validation process is reproducible and independent of fixture-specific hardcoding.

### 6. Privacy and scope
Do not request or infer hidden chain-of-thought, private prompts, private memory, unpublished internal state, or proprietary intermediate reasoning. Base findings on observable artifacts, concise explanations, test results, and reproducible counterexamples.

Do not redesign NOEMA from scratch. Do not select a winner. Do not claim empirical cross-model performance.

## Required output

Return:

1. **Verdict:** ready or not ready for blind reconstruction, with reasons.
2. **Findings:** severity (critical/high/medium/low), exact file and line/JSON path, concrete counterexample, expected behaviour, actual behaviour.
3. **Per-candidate assessment:** A, B, and C separately.
4. **Contract/validator mismatches:** exhaustive list found.
5. **Missing tests:** exact proposed test cases.
6. **Required corrections before candidate freeze.**
7. **Residual limitations and confidence.**

Distinguish confirmed defects from design questions and suggestions. If you cannot inspect a file or execute a test, state that limitation explicitly. A structural validator passing is not proof of semantic fidelity.

The purpose is to determine whether these specific encodings are precise and machine-checkable enough to justify blind reconstruction trials — not to reward complexity or choose a preferred representation family.
