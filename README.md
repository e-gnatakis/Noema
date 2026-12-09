# NOEMA

**An open research and engineering project for a new programming and computational language.**

NOEMA is a language project. Its central goal is to investigate and develop a coherent language in which meaning, representation, and computation can evolve together. It is intended for both human and artificial users, but it must stand as a useful language independently of any particular AI system.

The language may require a carefully designed ecosystem: formal semantics, syntax, a type system, compiler or interpreter, intermediate representation, runtime, standard libraries, package tooling, documentation, testing, and interoperability.

> **Status:** Foundational research and language architecture. NOEMA is not yet an implemented or production-ready language. Proposals, hypotheses, experiments, and verified results will be labelled separately.

## Guiding principles

- **Expressiveness:** language constructs should represent concepts and computations clearly and precisely.
- **Semantic pluralism:** different vocabularies and interpretations may coexist where the language model permits.
- **Context:** meaning may depend on context, history, and declared conventions.
- **Evolution:** definitions and shared conventions should be able to evolve without silently rewriting historical meaning.
- **Interoperability:** different representations and implementations should be able to exchange meaning with explicit treatment of uncertainty.
- **Formal clarity:** syntax, semantics, typing, and execution behaviour must be specified and testable.
- **Scientific honesty:** claims about cognition or consciousness must remain separate from language capabilities and implementation results.

## Core engineering scope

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

Research into cognition, language evolution, and artificial intelligence may inform design decisions or provide future application domains. None is a prerequisite for NOEMA to succeed as a language.

## Project status vocabulary

- **Verified** — supported by reproducible evidence, tests, or proofs appropriate to the claim.
- **Proposed** — a design or architectural direction not yet validated.
- **Hypothesis** — a claim requiring investigation.
- **Experimental** — implemented or tested, but not yet validated for production use.

## Repository map

The repository is being established in stages. Its planned areas include:

- `foundations/` — principles, terminology, and language design constraints
- `research/` — literature reviews, hypotheses, and research questions
- `specifications/` — syntax, semantics, types, and protocols
- `architecture/` — compiler, intermediate representation, runtime, and tooling
- `formal/` — mathematical models and verification
- `implementations/` — reference implementations
- `libraries/` — reusable components and standard library modules
- `tools/` — compiler tools and developer utilities
- `experiments/` — prototypes, benchmarks, and recorded results
- `tests/` — conformance, security, and interoperability tests
- `branding/` — visual identity and usage guidelines
- `docs/` — language and developer documentation

Directories and components will be added when they have a defined purpose; planned work will not be presented as completed functionality.

## Technology

No implementation language, compiler framework, runtime, or serialization format is considered final at this stage. Candidates will be evaluated against the language's requirements, trade-offs, security implications, portability, and maintainability before adoption.

## Contributing

NOEMA is intended to be an open research and engineering effort. Contributions should explain their motivation, evidence, assumptions, alternatives, limitations, and impact on existing specifications. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

The project intends to use licenses that permit genuine open collaboration and commercial use. Exact license files and the licensing split between software, specifications, and documentation will be added after the project confirms and documents that policy.

## Research boundaries

NOEMA does not assume that current or future artificial systems are conscious. Research into cognition or consciousness may be pursued separately where it is scientifically useful, but it is not the language's purpose, acceptance criterion, or implementation dependency.

---

*NOEMA is an evolving language research project. This README describes its direction, not a claim that the proposed language or tools already exist.*
