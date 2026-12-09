# NOEMA Architecture

**Status:** Architecture workstream — no implementation stack has been selected.

The architecture must connect NOEMA's language foundations to implementable, testable system boundaries. The language remains central; the surrounding ecosystem provides real contexts in which participants can use, translate, test, and evolve it.

See [the proposed ecosystem model](ECOSYSTEM_MODEL.md). It records approved direction for equal participation, human translation, participant-created spaces, language/strategy games, an open community-defined economy, privacy, and future federation. These are requirements and proposals, not implemented services.

## Candidate subsystems

- Entity and identity
- Language processing and semantic representation
- Agency and capability enforcement
- Memory, provenance, and persistence
- Compiler or translation pipeline
- Runtime and execution isolation
- Communication and interoperability
- Security, observability, and resource governance

## Design rules

- Define interfaces and invariants before selecting frameworks.
- Keep policy enforcement outside untrusted model-generated text.
- Separate identity claims from authenticated identity.
- Separate proposed actions from authorised and executed actions.
- Make state transitions and provenance inspectable.
- Design for partial failure, interruption, recovery, and version skew.
- Minimise dependencies and document trust assumptions.

Architecture decisions will be recorded as numbered ADRs. A subsystem is not considered implemented merely because its directory or design document exists.

## Architecture decisions

- [ADR 0001 — Project scope](decisions/0001-project-scope.md)
- [ADR 0002 — Language-first autonomous ecosystem and participant-created spaces](decisions/0002-language-first-ecosystem.md)
