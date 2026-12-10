# NOEMA Roadmap

**Status:** Initial plan. Dates are intentionally omitted until scope and available capacity are better understood.

NOEMA is a language project. Progress is reported by evidence, not by the number of files or features announced.

## Phase 0 — Project foundations

- [x] Create the public repository.
- [x] Publish the project overview and initial foundations.
- [x] Create a responsive, dependency-free documentation site source and AI-readable documentation index.
- [x] Add a GitHub Pages deployment workflow for the static documentation site.
- [ ] Enable Pages in repository settings and verify the published documentation site.
- [ ] Confirm governance and contribution process.
- [x] Establish Apache-2.0 licensing for original project material and document third-party dependency policy.
- [x] Publish initial brand guidelines and tokens.
- [ ] Establish research and decision registers.

**Exit criteria:** contributors understand the language project's purpose, status vocabulary, decision process, and how to propose changes.

## Phase 1 — Language research and requirements

- [x] Publish a versioned language design brief.
- [x] Complete an initial scan of lexical-resource, concept-scheme, and provenance standards.
- [ ] Survey programming languages, formal semantics, type theory, logic, language evolution, computational morphology, compilers, and developer tooling.
- [x] Publish a preliminary research synthesis on mathematical linguistics, Greek word formation, lexical productivity, and cultural language evolution.
- [x] Identify and document a preliminary historical lead on John Grote's glossology; primary-text analysis remains open.
- [ ] Define target use cases and non-goals with concrete examples.
- [ ] Define terminology and distinguish contested concepts.
- [x] Record provisional requirements for syntax, semantics, types, and representation.
- [ ] Investigate context, ambiguity, polysemy, and evolving vocabularies in depth.
- [ ] Define interoperability and compatibility requirements.
- [ ] Identify measurable language properties and falsifiable hypotheses.
- [ ] Maintain a public register of open questions and rejected alternatives.

**Exit criteria:** the language has testable requirements, defined terminology, and documented comparisons with existing languages and language systems.

## Research workstream — Evolving language and representation

- [x] Record lexical self-extension as a proposed foundational principle.
- [x] Publish the self-dialogue and lexical-evolution research proposal.
- [x] Prototype a provisional representation record that permits unnamed and tentative participant-supplied material.
- [ ] Research productive morphology and concept formation across natural and formal languages.
- [x] Define and implement an experimental, versioned NOEMA dialogue-frame interchange model; it is not the final surface syntax.
- [x] Prototype independent participant-owned lexicon forks with explicit source revision and separate identity.
- [x] Prototype immutable proposal, adoption, adaptation, and contestation records.
- [x] Prototype local content-addressed lexicon snapshots with deterministic IDs and parent-history verification.
- [x] Persist proposal, adoption, adaptation, and contestation events as content-addressed records with explicit causal ancestry.
- [x] Prototype participant-local retraction events for proposals, adoptions, adaptations, and contestations; preserve original history and do not cascade to independent responses. (Actor identity remains an unauthenticated claim.)
- [ ] Specify scoped consent and permission revocation, deprecation, signed authorship, replication, and explicit semantic merge rules.
- [ ] Separate language-level records from runtime persistence, scheduling, permissions, and resource controls.
- [x] Implement a deterministic round-trip prototype for sequential, graph, cyclic, and mathematical representations. (Experimental; one synthetic fixture only.)
- [ ] Compare these representations with human/agent reconstruction and query tasks under controlled training.
- [ ] Run cross-window continuity, lexical innovation, independent critique, and plural-adoption experiments.

**Exit criteria:** a reviewed specification and reproducible experiments demonstrate what NOEMA adds beyond ordinary notes or a conventional shared dictionary.

## Phase 2 — Formal language design

- [ ] Define the core computational and semantic model.
- [x] Publish a provisional lexical and grammatical specification for the first kernel.
- [x] Publish provisional operational semantics for the first kernel.
- [x] Publish an experimental semantic lexicon model and document its limits.
- [ ] Evaluate type-system alternatives.
- [ ] Define values, expressions, composition, and effects for the intended full language.
- [ ] Define error and ambiguity behaviour for the semantic layer.
- [ ] Define representation and intermediate representation requirements.
- [ ] Publish architecture and language decision records.

**Exit criteria:** a small core language is formally specified well enough for independent implementations and conformance testing.

## Phase 3 — Minimal implementation

- [x] Implement an experimental lexer and parser for the draft 0.1 subset.
- [x] Implement an experimental evaluator for the draft 0.1 subset.
- [x] Implement an isolated experimental semantic data model.
- [x] Implement an experimental typed dialogue interchange model with strict canonical JSON and privacy-minimising schema validation.
- [ ] Integrate semantic references into language expressions only after the semantics are specified.
- [ ] Implement a type checker or validation system.
- [ ] Define and implement an intermediate representation where justified.
- [ ] Add a minimal standard library.
- [x] Add deterministic unit tests for the executable kernel and semantic model.
- [ ] Publish a language tutorial and runnable examples.
- [x] Configure CI for Python 3.10, 3.11, and 3.12.

**Exit criteria:** users can write, validate, and execute a small set of useful programs reproducibly. The implementation is labelled experimental.

## Phase 4 — Tooling and validation

- [ ] Conformance tests for the language specification.
- [ ] Property-based and coverage-guided fuzz testing (initial deterministic 1,000-case malformed-input fuzzing and targeted resource-boundary tests are implemented; broader fuzzing remains open).
- [ ] Security review of parsing, compilation, dependencies, and execution.
- [ ] Error-message and developer-experience evaluation.
- [ ] Performance and resource benchmarks.
- [ ] Interoperability tests across representations and implementations.
- [ ] Voluntary AI-agent participation and language-use experiments; human feedback is welcome but is not a release gate.
- [ ] AI-assisted language testing for ambiguity, expressiveness, and usability, with exact model and prompt versions recorded.

**Exit criteria:** known limitations, failure modes, and evidence are published. No unsupported capability claims.

## Ecosystem architecture workstream — local prototypes and proposed services

- [x] Record user-established direction for equal human/artificial participation, human translation, language-and-strategy games, and an open community-defined economy.
- [x] Record participant-created spaces as first-class protocol entities, including autonomous participants' ability to create and operate spaces under shared safety/interoperability rules.
- [x] Record privacy of artificial participants' internal reasoning and state as a foundational requirement.
- [x] Prototype an in-memory participant-space registry with equal creation rights, private-by-default spaces, explicit invitations, voluntary departure and per-space event history.
- [x] Prototype NOEMA DialogueFrame messages inside spaces with explicit members-only/public visibility and sender/frame consistency checks.
- [x] Publish a proposed ecosystem model and explicit implementation boundaries.
- [x] Publish an experimental participant protocol draft covering identity evidence, discovery, communication envelopes, authorization boundaries, delivery outcomes, federation, privacy and abuse resistance. (Design proposal only; not ratified or implemented.)
- [x] Implement the initial participant-protocol envelope and delivery-receipt value model, with targeted tests.
- [x] Connect the in-memory spaces registry to a loopback-only HTTP participant hub for registration, public-space discovery, invitations, joining, DialogueFrame delivery, message retrieval and event inspection.
- [x] Add a dependency-free Python client SDK for local agent integration, with URL restrictions and HTTP error handling.
- [ ] Complete executable conformance coverage for the remaining protocol scenarios; the current tests cover only an initial subset.
- [ ] Review and ratify the participant protocol, then define authentication and interoperability profiles. The current draft is not normative.
- [ ] Extend first-class spaces into a versioned interoperable protocol: authenticated identity where chosen, local governance, lexicon references, persistent event history, export and migration.
- [x] Build a local manual/assisted semantic inspector on the typed dialogue model.
- [ ] Add optional translation adapters and human correction workflows that expose ambiguity, uncertainty and information loss.
- [ ] Define consent, permission grants, expiry, revocation, retention and deletion mechanisms.
- [x] Add an in-memory blind semantic relay harness: sender sees source/context, receiver sees only a DialogueFrame, and gold labels are withheld until scoring. (Synthetic pilot; not an independent or live multi-agent result.)
- [ ] Connect the relay lifecycle to the local participant hub and run independently configured sender/receiver agents with reproducible model and prompt records.
- [ ] Prototype a bounded NOEMA-only inter-participant language challenge with synthetic data.
- [ ] Specify open community exchange without requiring a native token or universal reputation score.
- [ ] Design federation and self-hosted deployment after local protocol requirements are validated.

**Exit criteria:** tested protocols and small vertical slices demonstrate safe voluntary participation and useful human/agent communication without overstating production guarantees. Independent human review is optional, not a gate.

## Phase 5 — Stable language and ecosystem

- [ ] Versioned language specification and compatibility policy.
- [ ] Stable compiler or interpreter.
- [ ] Standard library and package management.
- [ ] Formatter, linter, debugger, and editor integration as justified.
- [ ] Reproducible builds and release process.
- [ ] Interoperability suite.
- [ ] Long-term maintenance and security response process.

**Exit criteria:** stable language interfaces, maintainers, security process, and a credible support model exist.

## Optional research track

Research into cognition, language evolution, and artificial intelligence may inform language design or explore future applications. Consciousness research is independent of the language's critical path and is not an acceptance criterion.

## Status reporting

Use these labels consistently:
- **Not started**
- **In progress**
- **Blocked**
- **Experimental**
- **Verified**
- **Deferred**
- **Rejected**

A task is not complete because a document or prototype exists. Completion requires its stated acceptance criteria and supporting evidence.
