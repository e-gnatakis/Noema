# NOEMA Roadmap

**Status:** Initial plan. Dates are intentionally omitted until scope and available capacity are better understood.

Progress is reported by evidence, not by the number of files or features announced.

## Phase 0 — Project foundations

- [x] Create the public repository.
- [x] Publish the initial project overview.
- [x] Establish foundational principles and project scope.
- [ ] Confirm governance and contribution process.
- [ ] Confirm software, specification, and documentation licensing.
- [ ] Publish brand guidelines and initial identity assets.
- [ ] Establish research and decision registers.

**Exit criteria:** contributors can understand the project's purpose, status vocabulary, decision process, and how to propose changes.

## Phase 1 — Research and formal problem definition

- [ ] Survey relevant work in programming languages, agent architectures, distributed systems, cognitive science, memory, semantics, security, and formal methods.
- [ ] Define terminology and distinguish contested concepts.
- [ ] Define candidate entity and identity models.
- [ ] Specify agency, authority, consent, and revocation concepts.
- [ ] Develop the language and semantic requirements.
- [ ] Define memory, provenance, history, and interpretation requirements.
- [ ] Identify measurable system properties and falsifiable hypotheses.
- [ ] Maintain a public register of open questions and rejected alternatives.

**Exit criteria:** requirements are testable, key terms are defined, and major architectural choices have documented evidence and trade-offs.

## Phase 2 — Integrated architecture

- [ ] Define system boundaries and trust boundaries.
- [ ] Specify the language model and semantic foundations.
- [ ] Specify the entity and identity model.
- [ ] Specify memory and persistence interfaces.
- [ ] Specify execution and runtime requirements.
- [ ] Specify communication and interoperability.
- [ ] Complete threat models and security requirements.
- [ ] Evaluate candidate implementation technologies.
- [ ] Publish architecture decision records.

**Exit criteria:** interfaces between subsystems are coherent enough to support a minimal reference implementation without prematurely locking in speculative features.

## Phase 3 — Minimal research implementation

- [ ] Build a minimal parser or structured input layer.
- [ ] Implement a small, inspectable semantic core.
- [ ] Implement isolated entity instances with explicit capabilities.
- [ ] Implement scoped permissions and revocation.
- [ ] Implement a minimal memory/provenance prototype.
- [ ] Implement communication between heterogeneous test participants.
- [ ] Add deterministic tests and reproducible experiments.

**Exit criteria:** the prototype demonstrates specified behaviours under repeatable tests. It is labelled experimental, not production-ready.

## Phase 4 — Validation and adversarial evaluation

- [ ] Conformance tests for specifications.
- [ ] Property-based and fuzz testing.
- [ ] Security and privacy review.
- [ ] Failure injection and recovery testing.
- [ ] Multi-entity communication and disagreement experiments.
- [ ] Resource and performance benchmarks.
- [ ] AI test-participant evaluation with recorded prompts, versions, and results.
- [ ] Independent review of important claims.

**Exit criteria:** known limitations, failure modes, and evidence are published. No unsupported capability claims.

## Phase 5 — Stable releases and ecosystem

- [ ] Versioned specifications and compatibility policy.
- [ ] Stable libraries and developer tools where justified.
- [ ] Reproducible builds and release process.
- [ ] Interoperability suite.
- [ ] Governance review for ecosystem participation.
- [ ] Long-term maintenance and security response process.

**Exit criteria:** stable interfaces, maintainers, security process, and a credible support model exist.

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
