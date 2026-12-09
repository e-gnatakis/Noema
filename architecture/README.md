# NOEMA Architecture

**Status:** Architecture workstream — no implementation stack has been selected.

The architecture must connect the paradigm's conceptual foundations to implementable, testable system boundaries.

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
