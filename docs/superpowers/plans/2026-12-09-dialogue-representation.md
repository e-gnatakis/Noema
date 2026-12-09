# Dialogue Representation Core Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Add a strict, privacy-minimising typed dialogue representation and deterministic interchange format that can underpin NOEMA translation and agent communication.

**Architecture:** Add one dependency-free `noema.dialogue` module beside the current interpreter and semantic model. Use frozen dataclasses, closed enums, strict nested deserialisation and canonical JSON. Keep this semantic interchange layer separate from the executable grammar and future message transport.

**Tech Stack:** Python 3.10+, standard library only, unittest, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-09-dialogue-representation-design.md`

## Global Constraints

- Python reference implementation requires Python 3.10 or newer.
- Runtime dependencies remain empty; use the Python standard library.
- The reference kernel is experimental, not a production sandbox.
- Preserve ambiguity and provenance; do not silently select meanings.
- Actor identifiers are claims, not authenticated identity.
- No private chain-of-thought, hidden prompts, internal state, private memory or unpublished work is collected by default.
- Do not claim that the interchange JSON is final NOEMA surface syntax.
- Update tests and human/AI-readable documentation with behaviour changes.

## Review Focus

- Malformed nested objects, unknown keys and unknown enum values must raise DialogueModelError, not raw KeyError/TypeError.
- Ambiguous lexical candidates must remain unresolved unless an exact candidate is explicitly selected.
- Conditional operators must preserve direction; do not infer converse or inverse relationships.
- Questions, directives and reported claims must not be normalised into assertions by serialisation.
- Oversized or non-standard JSON values must be rejected before uncontrolled allocation or silent coercion.

---

### Task 1: Typed dialogue model and strict canonical interchange

**Files:**
- Create: `implementations/reference-python/src/noema/dialogue.py`
- Create: `implementations/reference-python/tests/test_dialogue.py`
- Modify: `implementations/reference-python/src/noema/__init__.py`

**Interfaces:**
- `DialogueFrame`, `Proposition`, `ConceptRef`, `SenseReference`, `SemanticArgument`, `Attribution`, `Condition`, `Reference`, and `Uncertainty` are immutable public dataclasses.
- Enums: `DialogueAct`, `Polarity`, `Modality`, `EpistemicStatus`, `AttributionMode`, `ConditionOperator`, `ReferenceStatus`, `UncertaintyDimension`.
- `DialogueFrame.to_dict() -> dict[str, object]`
- `DialogueFrame.to_json() -> str` returns canonical JSON.
- `DialogueFrame.from_dict(value: object) -> DialogueFrame` validates exact schema keys and types.
- `DialogueFrame.from_json(value: str) -> DialogueFrame` applies a bounded JSON input limit and strict validation.
- Public failures use `DialogueModelError(ValueError)`.

- [ ] **Step 1: Write failing tests** for the public API:
  - assertion and question survive JSON round-trip without changing speech act;
  - speaker and reported source remain distinct;
  - conditional operators preserve `if`, `only_if`, `unless` and `iff` direction;
  - multiple sense candidates remain unresolved until explicitly selected;
  - unresolved references and typed uncertainty survive round-trip;
  - canonical JSON is deterministic and Unicode-preserving;
  - frozen dataclasses reject mutation;
  - unknown fields, invalid enum values, invalid nested types, duplicate candidate IDs, invalid selections, malformed JSON and oversized JSON raise DialogueModelError;
  - raw source text, private reasoning, hidden prompts and internal-state fields are not accepted as frame fields.
- [ ] **Step 2: Run tests to verify RED** using the configured Python reference test command. Expected: import failure for missing `noema.dialogue`.
- [ ] **Step 3: Implement the minimum immutable model** in `dialogue.py`. Use strict helper functions for text, enum, object-key and tuple validation. Do not use permissive coercion.
- [ ] **Step 4: Implement canonical serialization and strict deserialization.** Use sorted keys, compact separators, `ensure_ascii=False`, `allow_nan=False`; enforce a 1,000,000-byte JSON limit before parsing.
- [ ] **Step 5: Export the stable draft API** from `noema.__init__` without changing the existing `run` API.
- [ ] **Step 6: Run the focused and complete reference suite.** Expected: all tests pass on Python 3.10, 3.11 and 3.12 in CI.
- [ ] **Step 7: Commit** as `feat: add typed NOEMA dialogue representation`.

### Task 2: Specification, documentation and status integration

**Files:**
- Create: `specifications/dialogue-v0.1/UTTERANCE_MODEL.md`
- Modify: `implementations/reference-python/README.md`
- Modify: `README.md`
- Modify: `ROADMAP.md`
- Modify: `docs/llms.txt`
- Modify: `noema.project.json`
- Modify: `research/SESSION_CONTINUITY.md`

**Interfaces:**
- The specification documents the exact public types and schema implemented by Task 1.
- Documentation must label the model experimental and explicitly distinguish it from final surface syntax, automatic translation, transport, identity and access control.

- [ ] **Step 1: Write the draft 0.1 dialogue model specification** with examples for a question, attributed report, conditional and ambiguous lexical reference.
- [ ] **Step 2: Update the reference implementation README** with the new module, API, tests and limitations.
- [ ] **Step 3: Update the project README, roadmap, AI index and machine-readable metadata** to distinguish implemented dialogue representation from unimplemented translator UI and autonomous hub.
- [ ] **Step 4: Append a dated session continuity entry** recording the user's decisions, implementation scope, test evidence and remaining boundaries.
- [ ] **Step 5: Run the full configured CI suite** and inspect the exact head's reference and CodeQL workflows.
- [ ] **Step 6: Commit** as `docs: specify NOEMA dialogue representation draft 0.1`.

## Review Focus follow-through

Task 1's tests cover all five failure classes above. Task 2 must preserve the same boundaries in the human and machine-readable documentation.

## Completion contract

The slice is complete only when the exact branch head passes the full reference CI matrix and documentation smoke tests, the CodeQL workflow completes, all public documentation accurately labels the feature experimental, and the draft PR is open against `feature/fuzz-and-resource-audit`. Do not merge any PR.
