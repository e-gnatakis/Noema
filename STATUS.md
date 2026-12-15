## Blind trial execution and scoring harness (2026-12-15)

- Added `tools/noema_language_evaluate.py` and six focused tests. The evaluator consumes a separate answer key plus decoder-response JSONL and produces per-trial structural scores and per-model/prompt/representation aggregates.
- It rejects duplicate, unknown, and missing trial IDs; malformed prediction metadata; invalid prompt hashes; non-UTC timestamps; invalid JSON; and outputs that fail `NOEMA-SEMANTIC-TARGET/0.1` validation.
- Each result preserves the raw decoder response, model ID/version, prompt version/hash, decoding settings, timestamp, case/repetition, and detailed score. It does not request or score private reasoning.
- Published `experiments/language/NOEMA-BLIND-TRIAL-EVALUATION-0.1.md` with packet-generation, isolated-decoding, response-capture, evaluation, and interpretation procedures.
- GitHub Actions run [49647609556](https://github.com/e-gnatakis/Noema/actions/runs/49647609556) passed **207 Python tests** on Python 3.12; the log records `Ran 207 tests in 0.202s`. The same run reproduced the byte metrics and verified the Python/Node.js 22 signing vector.
- This is evaluator infrastructure only. **No model decoding has been run**; independent decoder execution and actual prediction capture remain the next experimental gate.

## Language semantic audit and independent target (2026-12-15)

- Completed a maintainer-side, case-by-case audit of all eight language pilot examples. Corrected four English pairings: removed the unsupported expansion of `hf` (P01), removed an unsupported “new” claim about `rp_new` (P02), explicitly named the `status` relation (P04), and removed the unencoded “export” detail (P05).
- Audit record: `experiments/language/NOEMA-LANGUAGE-SEMANTIC-AUDIT-0.1.md`. This is an internal audit; no independent external audit is claimed.
- Replaced the structurally identical JSON/gold pairing with a representation-independent `NOEMA-SEMANTIC-TARGET/0.1` schema: stable profile, participants, ordered discriminated records for assertions, open items, reports, local state transitions, requests, and replies.
- Added `tools/noema_language_target.py` and tests for target structure, item/act identity, authorship preservation, reports, alternatives, local state scope, and request/reply correlation.
- Updated blind trial generation and byte metrics to validate the independent target and require JSON input to be structurally distinct from it.
- Re-measured UTF-8 totals after English corrections: controlled English **1,708 bytes**, compact JSON **2,705 bytes**, NOEMA-SX/0.2 **2,940 bytes**. NOEMA remains 8.7% larger than JSON and 72.1% larger than controlled English on this eight-case pilot.
- CI now runs the byte metrics as well as tests and cross-language vectors. Latest successful run [49638933078](https://github.com/e-gnatakis/Noema/actions/runs/49638933078): **200 tests passed** on Python 3.12; measured totals reproduced in CI.
- Published the exact output contract in `experiments/language/NOEMA-SEMANTIC-TARGET-0.1.md`; blind decoder instructions now specify the required root fields, record variants, and preservation rules. The target validator rejects unsupported root/record fields.
- Final CI after the closed-schema change: **201 tests passed** on Python 3.12 in [run 49639427374](https://github.com/e-gnatakis/Noema/actions/runs/49639427374).
- No blind model decoding has been run yet. The pilot is internally audited, not independently validated or representative of general AI communication.

# NOEMA Project Status

**Last updated:** 2026-12-15  
**Overall state:** Research and experimental formalization; pre-independent-system interoperability validation.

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
- Automated evidence: **176 tests passed** in GitHub Actions on Python 3.12 (run [49635276370](https://github.com/e-gnatakis/Noema/actions/runs/49635276370)); the job log records `Ran 176 tests in 0.069s`. The same job continues to run the shared canonicalization vectors in Node.js 22.
- Participant authentication: [NOEMA-PARTICIPANT-AUTH/0.1](experiments/validation/NOEMA-PARTICIPANT-AUTH-0.1.md) has an experimental implementation in tools/noema_sx02_auth.py. It verifies Ed25519 signatures using cryptography, binds actors to externally supplied context-scoped keys, checks active membership/key status, enforces proposer/acceptor authorization, checks proposal rosters against trusted policy, and provides merge_authenticated_histories to authenticate histories before causal merge.
- Participant-registry lifecycle: the experimental [design contract](experiments/validation/NOEMA-PARTICIPANT-REGISTRY-LIFECYCLE-0.1.md) and verifier in tools/noema_sx02_registry.py now support a caller-pinned Ed25519 authority, append-only sequence/hash-linked events, participant registration, key addition, two-proof key rotation (old-key authorization plus new-key possession), prospective key revocation, and membership deactivation/reactivation. The verifier derives immutable snapshots by sequence, so earlier snapshots retain earlier key status. The authentication layer now also verifies each signed NOEMA event against the exact registry snapshot hash and sequence it declares, and checks its signed policy version. A later key revocation therefore does not erase historical validity under an earlier snapshot, while use of that key against the later snapshot fails. The lifecycle and historical-binding implementation is covered by the 144-test CI run.
- Participant-registry governance: the experimental [governance contract](experiments/validation/NOEMA-PARTICIPANT-REGISTRY-GOVERNANCE-0.1.md) and tools/noema_sx02_governance.py add threshold-signed normal authority rotation, separately pinned recovery-threshold rotation, historical authority snapshots, and verification of participant lifecycle events under the active authority set. Fork analysis independently verifies both histories under the same external genesis and reports divergent valid branches without selecting a winner. Ten governance tests cover threshold enforcement, authority succession, recovery, duplicate/unknown signers, tampering, and forks. The implementation is experimental and not a production consensus or trust-discovery system.
- Authorization policy history: the experimental [policy-history contract](experiments/validation/NOEMA-AUTHORIZATION-POLICY-HISTORY-0.1.md) and tools/noema_sx02_policy.py add append-only policy versions, immutable policy digests, threshold-authorized updates bound to the latest verified governance snapshot, per-event policy version/hash references, action allowlists, and historical pending-resolution semantics. Proposals and acceptances remain governed by the policy snapshot pinned by the proposal; a later policy update does not silently rewrite the required roster. Eleven tests cover policy updates, threshold and hash binding, permission changes, unknown versions, pending proposals, and cross-version acceptance rejection.
- Governance freshness checkpoints: the experimental [checkpoint contract](experiments/validation/NOEMA-GOVERNANCE-CHECKPOINTS-0.1.md) and tools/noema_sx02_checkpoint.py add a separate externally witnessed Ed25519 threshold checkpoint. Verification requires the signed checkpoint sequence and head hash to match the exact latest sequence/hash derived from the supplied governance history; stale prefixes, stale checkpoints, and same-sequence divergent heads fail closed. Ten tests cover valid genesis pins, stale/incomplete histories, hash divergence, context mismatch, tampering, threshold failures, unknown/duplicate witnesses, and malformed sequence types. This does not discover the globally latest checkpoint or choose a social fork winner; checkpoint trust and distribution remain external.
- Cross-language signing and canonicalization vectors: [NOEMA-PARTICIPANT-AUTH-INTEROP-VECTORS/0.1](experiments/validation/NOEMA-PARTICIPANT-AUTH-INTEROP-VECTORS-0.1.md) publishes exact signing bytes, a SHA-256 digest, and an Ed25519 signature over Greek/astral Unicode and a UTF-16 ordering edge case. A shared boundary fixture exercises safe-integer limits, negative values, nested JSON, string escaping, fractional and out-of-range numbers, and lone surrogates. Python and Node.js 22 both run the accepted/rejected cases; Node also reconstructs the signing bytes and verifies the Ed25519 signature. This is limited two-implementation evidence, not proof of interoperability across independent systems. The new surrogate-object-key test exposed and led to correction of a Python validation defect before UTF-16 sorting.
- Explicit gaps: genesis and recovery trust configurations remain externally pinned; no hardware key custody, trust-anchor discovery, checkpoint publication/rotation, gossip, checkpoint consistency proofs, witness-equivocation detection, consensus, automatic fork choice, policy-history fork analysis, or policy-history merge is implemented. A stale but valid history prefix can still verify. The legacy authentication API still accepts a caller-supplied snapshot for compatibility; the lifecycle-bound verification API is separate. Policy-history genesis remains externally supplied, and participant-registry snapshots are not yet automatically bound to policy updates. Cross-language evidence remains limited to the Python reference and one JavaScript/Node verifier; additional independent implementations and broader malformed-input vectors are still needed. The legacy merge_concurrent_histories remains assertion-based, so callers must explicitly use the authenticated wrapper. Authentication does not establish semantic truth, roster completeness, consensus, automatic item-state projection, or commitment reconciliation. The registry is not a decentralized identity service. The event and resolution envelopes remain experimental, not canonical NOEMA serialization. Lexical validation is opt-in and limited to body expressions; complete semantic-position closure, complete qualification semantics, the full conformance corpus, and cross-model interoperability remain unimplemented or unverified.

A passing test suite establishes only the properties exercised by those tests. The candidate remains unratified and the branch is not merged into main.

## Language-first pilot (NOEMA-LANGUAGE-PILOT/0.1)

A language-first experimental slice has now been added in `experiments/language/`.

- `noema-language-pilot-0.1.json` contains eight executable messages: scoped assertion, unknown causal value, non-endorsing report, unresolved value and role-map alternatives, incomplete export with unknown magnitude, local commitment transition, explicit ASK/REPLY correlation, and an unasserted qualification type.
- `tests/validation/test_noema_language_pilot.py` runs each fixture through the existing SX/0.2 parser, frame validator, and `net_ops_02` lexical/role validator.
- [NOEMA-LANGUAGE-PILOT-0.1.md](experiments/language/NOEMA-LANGUAGE-PILOT-0.1.md) defines the next evaluation protocol: controlled-English, JSON, and NOEMA baselines; blind reconstruction; field-level semantic fidelity; ambiguity/attribution/uncertainty preservation; UTF-8 bytes; tokenizer-specific token counts; and latency.
- The initial CI run caught unclosed fixture boundaries. Those were corrected; the subsequent run passed **176 tests** on Python 3.12.
- This is structural and lexical acceptance evidence only. It does **not** yet establish that independent AI systems understand NOEMA, that it is more compact, or that it outperforms English or JSON.

## Language-first pilot and paired baselines (2026-12-15)

The experimental `NOEMA-LANGUAGE-PILOT/0.1` now has eight executable SX/0.2 messages, each accepted by the parser, frame validator, and `net_ops_02` lexical/role validator.

- Paired controlled-English and compact-JSON encodings plus source-independent gold semantic records: [NOEMA-LANGUAGE-BASELINES/0.1](experiments/language/NOEMA-LANGUAGE-BASELINES-0.1.md) and `experiments/language/noema-language-baselines-0.1.json`.
- Stable one-to-one pairing checks, JSON/gold equality checks, reproducible UTF-8 byte metrics, and a tested metrics CLI: `tools/noema_language_metrics.py`.
- First byte-size result over eight cases: controlled English **1,743 bytes**, compact canonical JSON **2,705 bytes**, NOEMA-SX/0.2 **2,940 bytes**. In this corpus, NOEMA is **8.7% larger than JSON** and **68.7% larger than controlled English**. This is a genuine initial compactness disadvantage, not evidence of model token cost or semantic quality.
- A deterministic structured reconstruction scorer in `tools/noema_language_score.py` reports exact match, field-level precision/recall/F1, missing fields, extra fields, and mismatched values. Explicit alternative arrays are order-insensitive; ordered act sequences are not. Six tests cover exact match, alternatives, unknown-vs-false, omissions/additions, sequence order, and JSON type distinctions.
- The paired corpus is maintainer-authored and requires independent semantic audit before blind trials. The JSON baseline is a direct serialization of the gold semantic record; English is concise controlled prose.
- Automated evidence: **187 tests passed** in GitHub Actions on Python 3.12 (run [49636971356](https://github.com/e-gnatakis/Noema/actions/runs/49636971356)); log records `Ran 187 tests in 0.179s`. The job also runs the shared canonicalization vectors in Node.js 22.
- Not yet done: independent audit of semantic pairings, blind reconstruction, repeated trials across models, tokenizer-specific token counts, and measured latency.

## Blind language trial infrastructure (2026-12-15)

- Added `tools/noema_language_trials.py` to generate randomized decoder packets and a separate answer key.
- Decoder packets contain only trial ID, common instructions, and one input message; they exclude gold records, case IDs, and representation labels. The answer key is a separate file and must never be supplied to decoders.
- Supports repeated trials and recorded random seeds for reproducibility. Eight cases × three representations × three repetitions produce 72 packets.
- Added six tests for packet isolation, complete case/representation coverage, repeat counts, deterministic shuffling, invalid pairings, and separate output files.
- **Methodological issue identified and documented:** the JSON baseline is currently the gold record serialized directly. It therefore acts as a copy-through control / structural upper bound, not an equal semantic-decoding challenge. Do not interpret a high JSON score as equivalent evidence of understanding. A common target independent of all input encodings is needed before comparative conclusions.
- No model trials have been run; the generator prepares files only.
- Automated evidence: **193 tests passed** on Python 3.12 in GitHub Actions (run [49637605965](https://github.com/e-gnatakis/Noema/actions/runs/49637605965)); log records `Ran 193 tests in 0.144s`. Node.js 22 canonicalization vectors remain part of the same workflow.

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

1. Publish cross-language signing test vectors and verify canonicalization interoperability.
2. Add authenticated policy-history lifecycle and clarify policy changes affecting pending resolutions.
3. Define independent freshness/checkpoint mechanisms and a participant-governed fork-resolution procedure without automatic winner selection.
4. Ensure every resolution evaluation path that claims authenticated agreement rejects or explicitly reports invalid acceptance events; preserve the distinction between structural merge and authenticated merge.
5. Define explicit participant-controlled commitment reconciliation without silently unioning state.
6. Specify semantic projection rules for selected events while preserving the complete immutable conflict history.
7. Add adversarial tests for partial imports, malformed resolution payload types, authorization failures, and incompatible event payloads.
8. Continue implementing the B11 semantic-conformance contract and its executable positive, negative, and counterexample tests.
