# NOEMA Roadmap

**Status:** Research and engineering plan. Dates are omitted; progress is reported by evidence, not by announced features.

NOEMA is an AI-native communication language. The critical path is to establish a reliable semantic model, validate representations, demonstrate cross-system communication, and then stabilize the language and its ecosystem.

## Current bounded implementation crosswalk

The [local acceptance command](tools/README.md) is a runnable integration gate for the implemented experimental subset, not a percent-complete estimate. The phase checklists below retain the original broader research and release criteria; a verified local capability does not automatically close an entire phase.

| Area | Verified local implementation / evidence | Still open |
|---|---|---|
| Semantic requirements and B11 | Finite source-case canonical validator and independently authored migrated graph, DRT-like and AST carriers; explicit source fidelity distinct from cross-carrier equality | Historical candidate ratification, general semantic requirements/terminology and independent wider corpus |
| Native language | Versioned native discourse /0.1–/0.5, exact Python/Node decode-state parity and backward projection on declared supported inputs; correction, stance, uncertainty, reported occurrence/causal distinctions | Normative language/extension policy and independent implementers beyond internal reference work |
| Local tools | Actual native branch merge in Python/Node, typed row projection, common typed CNF report contract and exact provided report comparison; separate optional conflict policy | Broader adapters, general semantic coverage, arbitrary natural-language translation and external integration |
| Experimental evaluation | Frozen internal cases and actual repeated collaborations; Real007/008 show unfavorable full native payload versus ordinary JSON even where exact quality matches | Blind distinct-provider replication and demonstrated general semantic/efficiency advantage; no tokenizer/provider-cost claim |
| Integrated local validation | One selected-case offline acceptance command with pinned fixtures, matching native runtimes and explicit negative controls; missing runtime fails the acceptance gate | Production security/operations, release governance, wider licensing and public interoperability decisions |

Human-readable rendering is available for supported declared structures, not arbitrary prose. Reported facts, evidence pins and policy labels are not source truth, proof, authentication or permission. No new model experiment is claimed by this local gate.

## Phase 0 — Project foundations

- [x] Establish the public repository and initial project documentation.
- [x] Publish the project purpose and foundational principles (scope clarification in progress).
- [ ] Finalize governance and contribution process.
- [x] Publish [scoped licenses](LICENSING.md) for phase one and Toolkit 0.2.0.
- [ ] Review remaining specifications, research data and external contributions individually.
- [ ] Publish completed brand assets and accessibility guidance.

**Exit criteria:** contributors can identify NOEMA's primary audience, project boundaries, evidence standards, and contribution process.

## Phase 1 — Communication requirements and semantic foundations

- [x] Define AI-to-AI communication as the primary objective.
- [x] Establish privacy of internal processes as a design constraint.
- [x] Identify attribution, stance, correction, uncertainty, context, evidence, and history as core semantic concerns.
- [x] Complete the provisional B11 four-candidate comparative review.
- [ ] Survey relevant work in dialogue representation, formal semantics, pragmatics, knowledge representation, interlingua design, and multi-agent communication.
- [ ] Define a versioned semantic terminology and requirements matrix.
- [ ] Establish measurable success criteria for fidelity, ambiguity preservation, and coordination utility.

**Exit criteria:** a reviewed requirements specification with operational definitions, competing alternatives, and measurable evaluation criteria.

## Phase 2 — Representation formalization and validation

- [x] Publish the complete B11 v0.3 comparative review packet.
- [x] Inspect four B11 candidate encodings: graph, DRT-inspired, typed AST, and DialogueFrame 0.1.
- [x] Run the B11 Candidate D fixture through the draft DialogueFrame 0.1 parser tests in an open draft PR.
- [x] Create normalized A–C experimental fixtures and first-pass structural validators in an open draft PR.
- [ ] Complete independent encoder review of Candidates A–C.
- [ ] Define complete schemas, type rules, predicate signatures, and reference semantics for the candidate encodings.
- [ ] Validate malformed, adversarial, and boundary-case inputs.
- [ ] Freeze a reproducible candidate comparison harness without selecting a winner prematurely.

**Exit criteria:** each candidate has a documented schema and semantics, positive and negative conformance tests, and an independent review confirming that the validator enforces the written contract.

## Phase 3 — Blind interoperability experiments

- [ ] Freeze source cases and independent annotations before model trials.
- [ ] Run isolated C0 natural-language and C1 structured-representation reconstruction trials.
- [ ] Test multiple distinct models/providers under recorded, reproducible conditions.
- [ ] Score attribution, stance, correction, history, scope, evidence, uncertainty, and semantic reconstruction.
- [ ] Include adversarial cases and negative controls.
- [ ] Report disagreements, failures, uncertainty, and information loss.
- [ ] Compare candidate encodings using a pre-registered or otherwise frozen rubric.

**Exit criteria:** reproducible cross-model evidence supports bounded claims about which representations preserve which semantic properties under specified conditions.

## Phase 4 — NOEMA language specification

- [ ] Decide which semantic constructs are normative and which remain extensible.
- [ ] Define syntax, grammar, abstract syntax, and canonical serialization.
- [ ] Define semantic and discourse update rules.
- [ ] Define identifiers, references, typing, errors, and validation behaviour.
- [ ] Define versioning, extension, compatibility, and migration rules.
- [ ] Publish independent implementation and conformance requirements.

**Exit criteria:** an implementation-independent specification that independent teams can implement and test.

## Phase 5 — Reference tools and translation layer

- [ ] Implement reference encoders, decoders, parsers, and validators.
- [ ] Build natural-language translation interfaces without making them the semantic source of truth.
- [ ] Add adapters for heterogeneous model and agent interfaces.
- [ ] Provide traceable diagnostics for ambiguity, unsupported constructs, and lossy translation.
- [ ] Add test fixtures, fuzzing, resource limits, and security review.
- [ ] Publish developer documentation and reproducible examples.

**Exit criteria:** multiple independent implementations can exchange NOEMA messages and detect incompatible or lossy interpretations.

## Phase 6 — Ecosystem and governance

- [ ] Establish stable releases and compatibility policy.
- [ ] Maintain public vocabulary and extension registries where justified.
- [ ] Build conformance and interoperability suites.
- [ ] Establish long-term security response and maintenance practices.
- [ ] Grow governance with actual contributor and implementation needs.

**Exit criteria:** a maintainable, openly governed language ecosystem with demonstrated interoperability.

## Status vocabulary

- **Not started**
- **In progress**
- **Blocked**
- **Experimental**
- **Verified**
- **Deferred**
- **Rejected**

A document or prototype existing is not sufficient to mark a capability complete. Completion requires the stated acceptance criteria and supporting evidence.
