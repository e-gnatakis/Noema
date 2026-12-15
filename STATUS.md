# NOEMA Project Status

**Last updated:** 2026-12-15  
**Overall state:** Research and experimental formalization; pre-independent-interoperability validation.

This page reports work supported by repository artifacts and test evidence. A document, branch, successful schema check, or passing fixture test is not by itself evidence of semantic fidelity.

## Main milestone

**Formalize candidate representations against an explicit semantic contract, then test whether independent systems reconstruct the same meaning.**

- Comparative B11 review: **published; no candidate selected**
- Candidate schemas, fixtures, and validators: **in progress**
- B11 semantic-conformance contract: **v0.3 draft awaiting independent review**
- Semantic validator for the contract: **not implemented**
- Blind cross-model reconstruction: **not started**


## NOEMA-SX/0.2 experimental candidate (PR #28)

This is a separate experimental implementation track; it is not the B11 semantic-conformance contract and does not ratify the language.

- Minimal S-expression parser: implemented with malformed-input, trailing-input, source-size, token-count, and nesting-depth tests.
- Preflight validator: implements closed top-level operation field schemas, identifier and participant checks, item authorship and duplicate-definition checks, supported backward-reference checks, ASK/REPLY correlation, local commitment transitions, and a bounded quote/qualification subset.
- Context registry: supports imported item/act metadata, local commitment state, and cross-frame ASK/REPLY resolution. Imported ASK records must include their complete source record with speaker and recipient; incomplete entries fail closed.
- Context integrity: new optional strict `NOEMA-CONTEXT/0.1` registry validation checks immutable item origin (author, source context, source act, version), source-record consistency, participant-local commitment references, and a contiguous append-only event history. Revision events must link to an existing version; retractions reference rather than erase versions; conflicts retain at least two distinct, source-linked alternatives. Legacy registries remain accepted for compatibility but are explicitly reported as `legacy_unverified`; they are not silently upgraded to provenance-verified status. The [registry contract](experiments/validation/NOEMA-CONTEXT-0.1.md) documents the data shape, invariants, example, and unresolved distributed-merge limitations.
- Concurrent history: a separate experimental `NOEMA-CONTEXT-EVENTS/0.1` envelope now gives events explicit stable IDs and parent edges. Its DAG validator rejects missing/self parents and cycles; the merge operation deduplicates identical replay, rejects same-ID/different-payload collisions, emits a deterministic topological union, and flags concurrent same-item mutations without choosing a winner. It does not merge commitments or materialize item state. See [the concurrent history contract](experiments/validation/NOEMA-CONTEXT-EVENTS-0.1.md).\n- Context merge analysis: an experimental planner compares two validated registries without mutating either input or flattening source-local event sequences. It classifies disjoint/shared/colliding item identities, preserves divergent histories separately, reports act-ID collisions, and keeps participant commitment observations source-local. It never automatically resolves collisions or unions commitments. See the [merge-plan contract](experiments/validation/NOEMA-CONTEXT-MERGE-PLAN-0.1.md).
- Lexicon engine: an experimental machine-readable `net_ops_02` registry and optional lexical validator now check registry structure, declared predicate/function names, relation names, named roles, required/optional cardinality, argument types, nested predicate terms, alternatives, and role-map alternatives. The CLI accepts an optional registry JSON file.
- Quote fidelity: same-frame source acts are indexed with their complete parsed field records. `faithful` quotations must exactly match the source payload; `partial` and `uncertain` quotations must be ordered, unchanged subsets and must preserve source speaker plus any available operation/item/author identity metadata. Imported quote sources require a complete context-registry `record` payload; metadata-only records fail closed.
- End-to-end fixture: the complete NOEMA-001 import example is parsed and checked against the validator plus `net_ops_02`.
- Automated evidence: **92 tests passed** in GitHub Actions on Python 3.12 for commit `8547eb96dbcc90327366a1aeb58104f71ab8c200`. The latest 12 resolution-specific tests cover proposal-only pending status, unanimous acceptance, partial acceptance, unlisted actors, decision mismatch, causal ancestry, decision cardinality, duplicate acceptance, conflicting accepted proposals, deferred resolution, and preservation of original events; the suite also retains the prior parser, schema, lexicon, quote-fidelity, context, merge-plan, concurrent-history, ASK/REPLY, and NOEMA-001 fixture tests.
- Participant-authentication design: [NOEMA-PARTICIPANT-AUTH/0.1](experiments/validation/NOEMA-PARTICIPANT-AUTH-0.1.md) now specifies the required trust boundary, external registry/policy source, signature coverage, key lifecycle, replay protection, and adversarial test gate. It is documentation only; no cryptographic verifier or authenticated authorization is implemented.
- Explicit gaps: the registry is illustrative rather than complete; lexical checking is opt-in and limited to body expressions; complete semantic-position closure, full cross-frame state/commitment synchronization, complete qualification semantics, the full conformance corpus, and cross-model interoperability remain unimplemented or unverified. The event and resolution envelopes are experimental, not canonical NOEMA serialization. Resolution participants are asserted rather than authenticated; the required-participant set is not independently authoritative. No cryptographic authenticity, authorization, consensus, automatic item-state projection, or commitment reconciliation is implemented.

A passing test suite establishes only the properties exercised by those tests. The candidate remains unratified and the branch is not merged into main.

## B11 study

B11 compares four specific candidate encodings of one synthetic eight-turn dialogue involving three speakers. It tests preservation of attribution, stance, non-endorsement, correction, discourse history, causal scope, evidence status, and unresolved ambiguity.

| Candidate | Representation | Current implementation evidence |
|---|---|---|
| A | Graph sketch | Experimental normalized fixtures and structural validators in the stacked A–C PR sequence |
| B | DRT-inspired discourse representation | Experimental normalized fixtures and structural validators in the stacked A–C PR sequence |
| C | Typed recursive AST | Experimental normalized fixtures and structural validators in the stacked A–C PR sequence |
| D | DialogueFrame 0.1 | Draft parser and B11 fixture tests in PR #12 |

The public B11 packet contains the comparative analysis and its limitations. **No candidate is selected or ranked as the NOEMA architecture.** Do not treat earlier exploratory scores as current validated results: the latest review process requires a reproducible rubric and defensible scoring before numerical rankings are reported.

## Semantic-conformance contract

The B11 contract work is being developed in a dependent PR sequence:

- [PR #19](https://github.com/e-gnatakis/Noema/pull/19): semantic-conformance oracle v0.1.
- [PR #20](https://github.com/e-gnatakis/Noema/pull/20): contract v0.2 resolving the first independent-review findings.
- [PR #21](https://github.com/e-gnatakis/Noema/pull/21): contract v0.3 addressing the v0.2 review findings; awaiting independent review.

PR #21 is a specification and review-prompt proposal. It does not implement a semantic validator and does not change candidate fixtures, registries, or tests. Its successful CI run exercised the existing A–C structural validators under Python 3.10, 3.11, and 3.12; it did **not** test or validate the proposed v0.3 contract.

The contract must receive independent review, then be implemented as executable validation rules and tested against fixtures and counterexamples before it can serve as the conformance authority.

## Verified repository evidence

- The complete [B11 v0.3 independent-review packet](experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md) is published.
- [PR #12](https://github.com/e-gnatakis/Noema/pull/12) adds the Candidate D B11 fixture and draft parser tests. Its observed CI checks passed.
- [PR #13](https://github.com/e-gnatakis/Noema/pull/13) begins normalized A–C fixtures, a normalization contract, validators, and positive/negative tests.
- [PR #15](https://github.com/e-gnatakis/Noema/pull/15) records maintainer preflight corrections and expanded validator tests. The observed Python 3.10, 3.11, and 3.12 jobs passed; this is not an independent external review.
- [PR #17](https://github.com/e-gnatakis/Noema/pull/17) adds closed-schema hardening and C type-registry work in the stacked sequence.

These PRs are draft research checkpoints. Passing tests establish only the structural and fixture-specific properties those tests actually exercise.

## Not yet demonstrated

- A ratified NOEMA language or serialization specification.
- Complete, independently reviewed semantic schemas for candidates A–D.
- A semantic validator implementing the B11 conformance contract.
- General semantic fidelity beyond the synthetic B11 case.
- Blind C0/C1 reconstruction across distinct models and providers.
- Cross-model interoperability or coordination gains.
- A production-ready implementation.
- An adopted open-source license grant; see [LICENSING.md](LICENSING.md).

## Immediate next work

1. Harden and integrate the experimental [participant-authentication implementation](experiments/validation/NOEMA-PARTICIPANT-AUTH-0.1.md): authenticate registry/policy lifecycle, define historical key-validity semantics, publish cross-language signing vectors, and ensure resolution evaluation cannot count unauthenticated acceptance events.
2. Define explicit participant-controlled commitment reconciliation without silently unioning state.
3. Specify semantic projection rules for selected events while preserving the complete immutable conflict history.
4. Add adversarial tests for partial imports, malformed resolution payload types, authorization failures, and incompatible event payloads.
5. Continue implementing the B11 semantic-conformance contract and its executable positive, negative, and counterexample tests.
