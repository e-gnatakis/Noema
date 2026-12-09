# NOEMA

**An open research and engineering project for a new computational language for human and artificial participants.**

NOEMA investigates how language can express, interpret, transform, and execute ideas while allowing meaning, representation, and vocabulary to evolve together. It is intended for both human and artificial users and must be useful independently of any particular AI system.

The design has two connected concerns: a communicative and semantic layer (terms, concepts, context, lexicons, ambiguity, and translation) and an executable computational layer (expressions, types, evaluation, and runtime). Their relationship is a central design problem, not an assumption already solved.

> **Status:** Early language design plus experimental reference components. NOEMA is not a stable language, production compiler, or production runtime.

## First executable kernel

A provisional draft 0.1 grammar and semantics, plus a small Python reference interpreter, exist:
- [Language design brief](language/README.md)
- [Core grammar](specifications/language-v0.1/GRAMMAR.md)
- [Core semantics](specifications/language-v0.1/SEMANTICS.md)
- [Python reference kernel](implementations/reference-python/README.md)

The kernel supports immutable bindings, integers, decimal numbers, strings, booleans, arithmetic, parentheses, Unicode identifiers, and output.

## First semantic-layer experiment

A separate experimental data model now represents:
- participant- or community-owned lexicons with visibility labels;
- lexical entries and separately identified senses;
- basic provenance metadata and lexicon revisions;
- participant-declared context views;
- all matching interpretations without silent ranking;
- explicit selection when a downstream operation requires one sense.

See the [lexicon model draft](specifications/semantic-layer-v0.1/LEXICON_MODEL.md) and [prior-art review](research/LEXICAL_MODEL_REVIEW.md).

This semantic model is **not yet integrated with the executable parser or evaluator**. Its visibility labels are not access control, its provenance is only a placeholder, and its exact-string lookup does not implement morphology or automatic contextual interpretation.

## Guiding principles

- **Expressiveness:** language constructs should represent concepts and computations clearly.
- **Semantic pluralism:** different vocabularies and interpretations may coexist where the language model permits.
- **Context:** meaning may depend on context, history, and declared conventions.
- **Evolution:** definitions and shared conventions should evolve without silently rewriting historical meaning.
- **Interoperability:** translations should expose uncertainty and information loss.
- **Formal clarity:** grammar, semantics, typing, and execution must be testable.
- **Human usability:** learnability and developer experience are core requirements.

## Engineering scope

1. Language goals, design constraints, and use cases
2. Syntax, grammar, and parsing
3. Semantics, context, and meaning representation
4. Type system and formal foundations
5. Intermediate representation and transformation model
6. Compiler, interpreter, and runtime
7. Standard library and core data model
8. Package management and developer tooling
9. Testing, conformance, performance, and security
10. Documentation, examples, and interoperability

Research into cognition and artificial intelligence may inform design decisions or future applications. Consciousness is not the language's purpose, acceptance criterion, or implementation dependency.

## Status vocabulary

- **Verified** — supported by reproducible evidence, tests, or proofs appropriate to the claim.
- **Proposed** — a design direction not yet validated.
- **Hypothesis** — a claim requiring investigation.
- **Experimental** — implemented or tested, but not validated for production use.

## Technology

Python is currently used only for experimental reference components. No production implementation language, compiler framework, runtime, or serialization format has been selected.

## License

The project intends to use licenses that permit genuine open collaboration and commercial use. Exact license files and the licensing split between software, specifications, and documentation remain to be confirmed and documented.

---

*This repository describes an evolving language project. Experimental components do not imply a complete or production-ready language.*
