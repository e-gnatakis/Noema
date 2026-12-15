# NOEMA Language Design Brief

**Version:** 0.1-draft  
**Status:** Design proposal; not a frozen specification.

## 1. Purpose

NOEMA is intended to be a new computational language for human and artificial participants. It should make it possible to express, interpret, transform, and execute ideas while acknowledging that meaning can be contextual, historically layered, and different across participants.

The project must not assume that one universal vocabulary is possible or desirable. It should investigate how private vocabularies, shared conventions, and translations can coexist without erasing differences.

## 2. Two connected language layers

The design must investigate two related but distinguishable layers:

### 2.1 Communicative and semantic layer

This layer concerns how participants express and interpret meaning:
- terms, concepts, and definitions;
- individual and community lexicons;
- context and pragmatic information;
- polysemy, ambiguity, vagueness, and disagreement;
- historical change and provenance of meanings;
- translation between different vocabularies and representations.

### 2.2 Computational and executable layer

This layer concerns how expressions become precise operations:
- values, expressions, and composition;
- types and constraints;
- evaluation and effects;
- state, errors, and resource boundaries;
- compilation, execution, and interoperability.

The layers must connect, but they must not be conflated. A word having several meanings does not mean an executable operation may behave nondeterministically without an explicit rule. The language must specify when interpretation is open and when computation requires a resolved meaning.

## 3. Design hypotheses

These are hypotheses to test, not settled requirements:

1. Meaning and representation can co-evolve.
2. A participant may maintain a local lexicon without forcing it on others.
3. Communities may voluntarily adopt shared terms and conventions.
4. A single term may have multiple valid meanings in different contexts.
5. Ambiguity may be preserved for expression but must be surfaced when it affects consequential computation.
6. Translation should expose information loss, uncertainty, and unresolved disagreement.
7. Historical definitions should remain inspectable after a term evolves.
8. Human learnability and implementation feasibility are first-class constraints.

## 4. Initial requirements

A future stable design should provide:

- a precise formal grammar for executable constructs;
- a compositional semantic model;
- an explicit account of context and meaning resolution;
- Unicode-aware identifiers and text handling, with normalization and security rules;
- a model for local and shared lexicons;
- versioned definitions and compatibility rules;
- deterministic execution semantics where programs execute;
- clear diagnostics for invalid or unresolved expressions;
- a testable interoperability model;
- documentation suitable for human learners and machine-readable tooling.

## 5. Non-goals for the first kernel

The first executable kernel will not attempt to implement:
- a complete natural language;
- autonomous agents or a consciousness model;
- distributed consensus over meaning;
- a universal ontology;
- a production-grade compiler or runtime;
- a complete static type system;
- a package manager or editor ecosystem.

These may be explored later if supported by requirements and evidence.

## 6. First implementation slice

The first reference kernel is intentionally small:
- immutable local bindings using `let`;
- integer and decimal literals;
- string and boolean literals;
- arithmetic expressions and parentheses;
- `print` for observable output;
- Unicode identifiers;
- explicit syntax, name, type, and evaluation errors.

This kernel is not the final language design and does not yet implement the distinctive semantic/lexicon layer. Its purpose is to establish a testable execution foundation while the larger semantics are researched.

## 7. Candidate design questions

Do not settle these by intuition alone:
- Is NOEMA primarily a language for communication, computation, or a unified model of both?
- What is the primitive unit of meaning: token, concept, relation, proposition, or something else?
- How should context be declared, inherited, scoped, and inspected?
- How should local definitions coexist with shared definitions?
- How should competing definitions be represented and negotiated?
- What does it mean for two expressions in different representations to be equivalent?
- Which type-theoretic foundation best supports the intended semantics?
- Which parts should be statically checked, dynamically resolved, or explicitly negotiated?

## 8. Evaluation criteria

Every major design proposal should be evaluated for:
- expressive power;
- learnability and readability;
- semantic precision;
- ability to preserve meaningful ambiguity;
- deterministic execution where required;
- interoperability and translation fidelity;
- implementability and performance;
- security and resistance to spoofing or injection;
- compatibility and evolution;
- demonstrable advantages over existing languages and protocols.

A feature should not be accepted merely because it is novel.

## 9. Research note: Greek and mathematical glossology

Greek is a useful source of research questions because its morphology, derivational patterns, compounds, historical layers, and productive word formation offer rich material. NOEMA should investigate computational morphology, historical lexicography, semantic change, and formal models of word formation.

The phrase **mathematical glossology** is recorded as a user-proposed research direction, not assumed to be an established discipline with a settled definition. We should identify the intended historical work and related fields before adopting the term formally.

## 10. Decision policy

This brief is versioned and revisable. The core requirements should be changed through documented proposals with examples, counterexamples, trade-offs, and migration implications. The language should not be locked into a surface syntax before its semantic model is sufficiently understood.
