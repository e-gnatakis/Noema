# B11 Closed-Schema and Validator Hardening Report v0.1

**Status:** Proposed B11 experimental validation layer  
**Branch:** `hardening/b11-closed-schemas-v0.1`  
**Parent:** `formalize/b11-schema-registry-v0.1` (PR #16)  
**Scope:** Candidate A, B and C B11 fixtures and their versioned registries

## 1. Purpose

This change hardens the normalized B11 fixtures against malformed structure and ambiguous registry declarations. It does not define a universal NOEMA type system, complete semantics for AMR/UMR, DRT or ASTs, or establish semantic equivalence between candidates.

The implementation remains dependency-free and uses Python's standard library.

## 2. Changes

### Candidate A

- Enforces exact top-level, participant, turn, node, edge and alternative object fields.
- Rejects unknown fields and missing required fields.
- Restricts node attributes and their values to the B11 contract.
- Validates the versioned relation registry itself: exact fields, unique IDs, non-empty endpoint kinds, direction, definitions and a closed commitment-effect vocabulary.
- Continues to enforce relation endpoint-kind compatibility.
- Requires the four exact B11 alternative IDs, targets, and ordered reading labels.

### Candidate B

- Enforces exact top-level, participant, turn, update, referent, condition, argument and alternative object fields.
- Rejects unknown fields and missing required fields.
- Validates the predicate registry itself, including exact entry shapes, unique predicate IDs, contiguous argument positions, argument types, closed commitment-effect vocabulary, and equality of declared arity with signature length for every registered predicate.
- Uses the registry's declared arity directly during fixture validation.
- Adds an explicit versioned referent-kind vocabulary and rejects undeclared referent kinds; predicate signatures must reference only kinds in that vocabulary.
- Checks update speaker identity against the corresponding source turn.
- Requires the four exact B11 alternatives and their exact reading labels.

### Candidate C

- Adds `b11-candidate-c-type-registry-v0.1.json`, a versioned registry for B11 AST acts, nodes and value constructors.
- Registry entries declare required fields, optional fields, field value types, child-type constraints, and typed reference constraints.
- Enforces exact fields and field value types for registered typed objects.
- Requires stable `node_id` values for node-category constructors.
- Validates registry structure, unique type IDs, field declarations, and referenced type names.
- Checks node, turn and participant reference namespaces; checks declared target types for constrained references, including typed reference arrays.
- Rejects unknown AST constructors, dotted-path references, unknown fields, missing fields, wrong child types and wrong reference target types.
- Requires the exact four B11 alternatives and their exact reading labels.

### JSON parsing

- Fixture and registry loading rejects duplicate object keys and non-standard JSON constants such as `NaN`.

### Tests

New negative tests cover unknown and missing fields, malformed registries, duplicate registry identifiers, inconsistent predicate arity, changed ambiguity readings, invalid constructor field types, and a reference to an existing but semantically incompatible AST node.

## 3. What this establishes

A successful validation run establishes that the supplied B11 fixtures satisfy the implemented closed structural contract and selected B11-specific invariants.

It does **not** establish:
- complete model-theoretic or denotational semantics;
- operational commitment-transfer or discourse-update semantics;
- general-purpose DRS accessibility/negation semantics;
- semantic equivalence between independently produced encodings;
- canonical encoder/decoder round-trip behavior (no general encoder/decoder pair is implemented here);
- cross-model semantic fidelity or a preferred candidate.

The commitment-effect fields remain a closed vocabulary of labels, not executable semantic rules.

## 4. Validation evidence\n\n- GitHub Actions workflow: `B11 candidate validation`, run #6 (`49054841153`).\n- Tested commit: `43a9e4cb4e0295cb62fdc58a05d2db6794d308a7`.\n- Python matrix: 3.10, 3.11 and 3.12; all three jobs completed successfully.\n- Test count: 32 tests per runtime.\n- The first run exposed an incorrectly required optional `Decrease.scope` field in Candidate C. The registry was corrected to allow absence while enforcing the `Environment` child type when present; the corrected run passed.\n\n## 5. Remaining work

1. The focused B11 test suite now passes in GitHub Actions on Python 3.10, 3.11 and 3.12 (32 tests per runtime) for commit `43a9e4cb4e0295cb62fdc58a05d2db6794d308a7`; retain this run as the current structural-validation evidence.
2. Obtain a fresh independent review of the hardening commit, including the Candidate C type registry.
3. Specify normative operational semantics for each candidate profile without conflating the three representation families.
4. Define canonical serialization and implement round-trip tests if/when encoders and decoders are added.
5. Keep blind C0/C1 reconstruction blocked until the independent reviewer confirms the written contract and implementation are aligned and the remaining semantic requirements are addressed.

## 6. Status boundary

This is a structural-hardening milestone, not completion of B11 formalization. No candidate is selected. The four ambiguity alternatives remain open. No external telemetry or hidden model reasoning is required or collected.
