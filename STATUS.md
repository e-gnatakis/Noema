# NOEMA Project Status

**Last updated:** 2026-12-13  
**Overall state:** Research and experimental formalization.

This page reports work supported by repository artifacts and test evidence. It does not treat the existence of a document or branch as proof that a capability is complete.

## Main milestone

**Establish and validate a representation capable of preserving discourse meaning before blind cross-model trials.**

- Research review: **provisionally complete**
- Candidate formalization: **in progress**
- Independent encoder review: **pending**
- Blind cross-model reconstruction: **not started**

## B11 study

B11 compares four specific candidate encodings of one synthetic eight-turn dialogue involving three speakers.

| Candidate | Representation | Current state |
|---|---|---|
| A | Graph sketch | Normalized fixture and first-pass validators in draft PR #13 |
| B | DRT-inspired discourse representation | Normalized fixture and first-pass validators in draft PR #13 |
| C | Typed recursive AST | Normalized fixture and first-pass validators in draft PR #13 |
| D | DialogueFrame 0.1 | Runtime parser/round-trip tests in draft PR #12 |

The comparative scores remain provisional: A 9/14, B 10/14, C 11/14, D 8/14. These scores apply only to the specific B11 sketches and the stated rubric. They do not rank entire representation families or select a NOEMA architecture.

## Verified repository evidence

- The complete [B11 v0.3 review packet](experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md) is published.
- [PR #12](https://github.com/e-gnatakis/Noema/pull/12) adds the B11 Candidate D fixture and tests against the draft DialogueFrame 0.1 parser. Its tests passed in the observed CI matrix.
- [PR #13](https://github.com/e-gnatakis/Noema/pull/13) adds normalized A–C fixtures, a first-pass normalization contract, validators, and positive/negative tests.
- [PR #15](https://github.com/e-gnatakis/Noema/pull/15) records a maintainer preflight that found and corrected mis-targeted measurement ambiguity alternatives, inconsistent DRS predicate arity, and missing endpoint/argument type checks. Its expanded validator tests passed in the observed Python 3.10, 3.11, and 3.12 CI jobs. This is not an independent external review.

Both PRs are open drafts on a stacked branch sequence. Passing tests establish only the tested structural and fixture-specific invariants.

## Current review findings

The A–C preflight report is [B11-CANDIDATE-ABC-ENCODER-PREFLIGHT-REVIEW-v0.1.md](https://github.com/e-gnatakis/Noema/blob/review/b11-abc-encoder-preflight/experiments/validation/B11-CANDIDATE-ABC-ENCODER-PREFLIGHT-REVIEW-v0.1.md). It documents the corrected issues and the remaining formalization gaps. The candidates are not ready for blind reconstruction.

## Not yet demonstrated

- A ratified NOEMA language or serialization specification.
- Complete, independently reviewed schemas and semantic rules for candidates A–D.
- General semantic fidelity beyond the B11 test case.
- Blind C0/C1 reconstruction across distinct models/providers.
- Cross-model interoperability or coordination gains.
- A production-ready implementation.
- A confirmed open-source license grant; see [LICENSING.md](LICENSING.md).

## Immediate next work

1. Complete independent encoder review of A–C.
2. Resolve review findings and align the written contract, fixtures, and validators.
3. Expand positive, negative, and adversarial tests.
4. Freeze the candidate encodings and comparison protocol.
5. Run isolated blind reconstruction trials and publish the results, including failures and limitations.
