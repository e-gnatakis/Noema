# B11 Candidates A–C Encoder Preflight Review v0.1

**Status:** Maintainer preflight review; not an independent external review.  
**Reviewed branch:** `review/b11-abc-encoder-preflight`  
**Scope:** Normalized A–C fixtures, normalization contract, and first-pass validators.  
**Decision:** Not ready for blind reconstruction. Findings below are corrected or explicitly retained as limitations.

## 1. Summary

The first-pass validators were too permissive in several semantically important places. In particular, Candidate A and Candidate B both attached the Turn 7 measurement-target ambiguity to the disputed-status object, conflating two distinct ambiguities. Candidate B also used `reports` with inconsistent arity and had no predicate signature enforcement. These issues are corrected in this preflight branch with fixture changes and negative tests.

The revised validators check additional invariants, but they are still purpose-built B11 validators rather than complete formal language implementations or exhaustive JSON Schemas.

## 2. Findings and dispositions

### F-01 — Measurement-target ambiguity was attached to disputed status
**Severity:** High  
**Affected:** Candidates A and B  
**Evidence:** In A, `alt_measurement_target` targeted `status_1`. In B, it targeted `r_status1`. Those objects represent the attributed meaning of “disputed”, not the target of “measurement”.

**Correction:** Candidate A now declares `measurement_target_1` with kind `measurement_target`; Candidate B now declares `r_measurement_target` in K7 with the corresponding kind. The measurement alternative points to those dedicated objects. The validator enforces target kinds and negative tests reject the former misbinding.

### F-02 — Candidate B overloaded the predicate `reports`
**Severity:** High  
**Affected:** Candidate B  
**Evidence:** K2 used `reports` with three arguments; K8 used it with two. The first records reported attribution; the second records a current discourse reference.

**Correction:** K8 now uses `refers_to_current`. The validator defines a fixed signature for each predicate used in the fixture and rejects arity mismatches.

### F-03 — Candidate B did not enforce predicate argument types or scalar literals
**Severity:** High  
**Affected:** Candidate B  
**Evidence:** The earlier validator checked only that arguments were singleton objects and that referenced IDs were accessible. It did not enforce referent kinds, predicate arity, or JSON-scalar literal values.

**Correction:** The preflight validator now checks the declared signatures for the B11 predicate inventory, referent kinds, arity, and scalar literal values. Negative tests cover arity and non-scalar literal rejection.

### F-04 — Candidate A did not enforce relation endpoint kinds
**Severity:** High  
**Affected:** Candidate A  
**Evidence:** The earlier validator accepted any declared node, participant, or turn as either endpoint, regardless of the relation.

**Correction:** The preflight validator now checks endpoint-kind compatibility for every relation used by the fixture. A negative test confirms that a report-to-telemetry edge cannot be substituted for a report-to-proposition edge under `reports`.

### F-05 — Candidate C alternative targets needed type checks
**Severity:** Medium  
**Affected:** Candidate C  
**Evidence:** The earlier validator checked that each alternative target node existed, but did not check that the target had the expected AST type.

**Correction:** The preflight validator now checks the target type for each of the four B11 alternatives. A negative test rejects a measurement alternative redirected to the disputed-status node.

## 3. Remaining limitations

1. **Not exhaustive schemas:** A–C still lack complete closed-object schemas, required/optional-field enforcement, and unknown-field rejection.
2. **Candidate A vocabulary governance:** The relation vocabulary is a validator-local closed set, not yet a separately versioned normative vocabulary with formal denotational definitions.
3. **Candidate B semantics:** The signatures are B11-specific and need a versioned predicate registry defining truth conditions, commitment effects, update behaviour, and negation/accessibility rules.
4. **Candidate C type system:** The validator checks reference existence and alternative target types, but does not yet enforce compatible types for every node-reference field or complete constructor schemas.
5. **Round-trip:** A–C do not yet have canonical encoder/decoder round-trip tests.
6. **Independent review:** This is a maintainer preflight. A separate reviewer must inspect the contract, fixtures, validators, and negative tests before the candidate freeze.
7. **Semantic fidelity:** No validator can establish that the encodings preserve meaning beyond the invariants it tests. Blind reconstruction remains unstarted.

## 4. Gate decision

**Do not begin blind C0/C1 reconstruction yet.**

The next gate is to complete the normative, machine-checkable schemas and semantic registries; add exhaustive malformed-input and round-trip tests; and obtain independent encoder review. Only then should the normalized candidates be frozen for blind trials.

No candidate is selected. These findings concern the specific B11 fixtures, not the general merits of graph, DRS, or AST representation families.
