# NOEMA Roadmap

**Status:** Initial plan. Dates are intentionally omitted until scope and available capacity are better understood.

NOEMA is a language project. Progress is reported by evidence, not by the number of files or features announced.

## Phase 0 — Project foundations

- [x] Create the public repository.
- [x] Publish the initial project overview.
- [x] Establish foundational principles and project scope.
- [ ] Confirm governance and contribution process.
- [ ] Confirm software, specification, and documentation licensing.
- [ ] Publish brand guidelines and initial identity assets.
- [ ] Establish research and decision registers.

**Exit criteria:** contributors understand the language project's purpose, status vocabulary, decision process, and how to propose changes.

## Phase 1 — Language research and requirements

- [ ] Survey relevant work in programming languages, formal semantics, type theory, logic, language evolution, compilers, and developer tooling.
- [ ] Define target use cases and non-goals.
- [ ] Define terminology and distinguish contested concepts.
- [ ] Specify requirements for syntax, semantics, types, and representation.
- [ ] Investigate context, ambiguity, polysemy, and evolving vocabularies.
- [ ] Define interoperability and compatibility requirements.
- [ ] Identify measurable language properties and falsifiable hypotheses.
- [ ] Maintain a public register of open questions and rejected alternatives.

**Exit criteria:** the language has a clear design brief, testable requirements, defined terminology, and documented comparisons with existing languages.

## Phase 2 — Formal language design

- [ ] Define the core computational model.
- [ ] Specify lexical and grammatical structure.
- [ ] Define static and dynamic semantics.
- [ ] Evaluate type-system alternatives.
- [ ] Define values, expressions, composition, and effects.
- [ ] Define error and ambiguity behaviour.
- [ ] Define representation and intermediate representation requirements.
- [ ] Publish architecture and language decision records.

**Exit criteria:** a small core language is formally specified well enough for an independent parser and semantic implementation.

## Phase 3 — Minimal implementation

- [ ] Build a lexer and parser.
- [ ] Implement syntax and semantic diagnostics.
- [ ] Implement the initial type checker or validation system.
- [ ] Implement a minimal interpreter or compiler pipeline.
- [ ] Define and implement an intermediate representation where justified.
- [ ] Add a minimal standard library.
- [ ] Add deterministic unit, property, and conformance tests.
- [ ] Publish a language tutorial and runnable examples.

**Exit criteria:** users can write, validate, and execute a small set of useful programs reproducibly. The implementation is labelled experimental.

## Phase 4 — Tooling and validation

- [ ] Conformance tests for the language specification.
- [ ] Property-based and fuzz testing.
- [ ] Security review of parsing, compilation, dependencies, and execution.
- [ ] Error-message and developer-experience evaluation.
- [ ] Performance and resource benchmarks.
- [ ] Interoperability tests across representations and implementations.
- [ ] External developer review.
- [ ] AI-assisted language testing for ambiguity, expressiveness, and usability, with exact model and prompt versions recorded.

**Exit criteria:** known limitations, failure modes, and evidence are published. No unsupported capability claims.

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
