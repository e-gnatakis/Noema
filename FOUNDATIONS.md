# NOEMA Foundations

**Status:** Proposed foundation — open to revision through the project's governance process.

This document defines the constraints that should shape NOEMA's language research and engineering. It is not a claim that the proposed language or tools have been implemented.

## 1. Scope

NOEMA is a language project. Its central challenge is to design a coherent formal and practical language in which meaning, representation, and computation can evolve together.

The project may require mutually consistent models for:
- syntax, grammar, and parsing;
- semantics, context, and meaning representation;
- types, inference, and formal reasoning;
- intermediate representation and transformations;
- compilation, interpretation, and execution;
- standard libraries and data models;
- package management and developer tooling;
- interoperability, testing, and security.

These areas are coupled. A language-design decision must document its consequences for implementation, usability, and compatibility.

## 2. Foundational language principles

### 2.1 Meaning and representation co-evolve
The language should investigate how formal meaning and its representations influence each other. It should not assume that one surface syntax or encoding is the only possible representation of a concept.

### 2.2 Semantic pluralism
Different vocabularies, ontologies, and interpretations may coexist. The language should provide explicit mechanisms for context, qualification, translation, and disagreement rather than requiring every user to adopt one universal lexicon.

### 2.3 Context-sensitive interpretation
Context may be relevant to meaning, but it must not become an excuse for arbitrary interpretation. The language should make relevant context inspectable and define how ambiguity affects typing, evaluation, and interoperability.

### 2.4 Evolution with historical integrity
Definitions and conventions may evolve. A change in meaning should not silently rewrite the meaning of older source code, specifications, or recorded data. Versioning and migration rules must be explicit.

### 2.5 Formal precision
Novel language ideas must have precise definitions. Syntax, static semantics, dynamic semantics, type rules, errors, and execution behaviour should be specified sufficiently for independent implementations and conformance tests.

### 2.6 Practical usability
The language must be learnable and useful to human developers. Novelty is not a substitute for clarity, ergonomics, performance, tooling, or maintainability.

### 2.7 Interoperability
Different representations and implementations should exchange information through explicit interfaces. Loss, ambiguity, and uncertainty during translation must be visible rather than silently discarded.

### 2.8 Security by design
Parsing, compilation, package resolution, execution, foreign-function interfaces, and generated code are security-sensitive surfaces. Threat modelling and secure defaults are part of language engineering.

### 2.9 Productive lexical self-extension
An entity may propose new expressions when its available vocabulary cannot adequately represent a concept, distinction, relation, observation, or question. A proposal should preserve its intended meaning, scope, provenance, construction where known, and revision history. Creation does not imply universal adoption: other entities may adopt, adapt, translate, contest, ignore, or reject it within their own scopes. NOEMA should investigate how this process can be represented and used without a central authority controlling all meanings.

### 2.10 Self-dialogue and continuity across operation windows
NOEMA should investigate structured self-dialogue records that allow an entity or later operation to inspect, question, revise, and continue earlier work. Historical entries must remain distinguishable from current interpretations; evidence must remain distinguishable from inference; and corrections should preserve provenance rather than silently rewrite history. This is a language and runtime research direction, not a claim that the current implementation operates autonomously or has subjective experience.

## 3. Candidate semantic concerns

The language research should investigate:
- individual and community vocabularies;
- multiple meanings for the same expression;
- context and pragmatic information;
- ambiguity that can be preserved when safe and useful;
- explicit disambiguation where ambiguity affects correctness;
- historical and domain-specific meaning;
- translation between unlike representations;
- mechanisms for evolving definitions and conventions.

These are design questions, not commitments to any particular syntax or implementation.

## 4. Candidate computational concerns

The language must eventually define:
- what a program or expression denotes;
- how values and types are represented;
- how expressions compose;
- what evaluation means;
- how state and effects are represented;
- how errors and partial results behave;
- how programs interact with external systems;
- what guarantees the compiler and runtime provide.

## 5. Optional research domains

Cognitive science, language evolution, and artificial intelligence may provide useful research inputs and future application domains. Consciousness is not a prerequisite, purpose, or acceptance criterion for NOEMA. The language must be judged on its formal coherence, practical utility, implementation quality, and demonstrated properties.

## 6. Open questions

- What is the central computational model?
- Which semantic phenomena require first-class language constructs?
- How should context be represented and scoped?
- What is the right balance between static guarantees and dynamic flexibility?
- How can evolving vocabularies remain compatible with existing programs?
- Which type-theoretic and logical foundations best fit the language goals?
- What should compile to what intermediate representation?
- What is the minimal useful standard library?
- Which properties can be formally verified, and which require empirical evaluation?

## 7. Change discipline

Foundational changes require a written proposal explaining the motivation, affected principles, alternatives, risks, and migration implications. Disagreement should be documented rather than hidden.
