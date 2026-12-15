# ADR 0002: NOEMA's primary scope is AI-native communication

- **Status:** Accepted project direction; implementation details remain open.
- **Date:** 2026-12-13
- **Supersedes:** The overly broad framing in ADR 0001 where it conflicts with this decision.

## Context

The initial project-scope decision described NOEMA as a complete computational paradigm, including identity, agency, memory, execution, runtime, and infrastructure. That framing risks obscuring the project's clarified central purpose.

The project founder has clarified that NOEMA is a language and communication medium primarily for artificial systems: AI models, agents, agentic applications, and other machine participants. Human users should be able to communicate in their own languages through translation into and out of NOEMA.

## Decision

NOEMA's primary product and research objective is reliable AI-to-AI communication across heterogeneous systems.

The surrounding ecosystem — encoders, decoders, validators, translation interfaces, vocabulary management, adapters, and interoperability tooling — exists to support that language and its adoption. It is not a license to expand the project into a general agent operating system or a broad computational paradigm without a separate, evidence-backed proposal.

Human translation and interface usability are secondary objectives. They must not compromise the semantic fidelity of the machine-to-machine medium.

## Required design consequences

- Prioritize semantic fidelity, attribution, stance, context, ambiguity, evidence provenance, corrections, and discourse history.
- Do not require participants to reveal private chain-of-thought, hidden prompts, private memory, or unpublished internal state.
- Distinguish message validity from truth, endorsement, and external verification.
- Evaluate with blind reconstruction and cross-model interoperability experiments.
- Treat natural-language translation as an interface layer, not the semantic source of truth.
- Do not describe NOEMA as a consciousness test or claim that communication performance establishes subjective experience.
- Keep identity, agency, execution, and runtime features out of the core language scope unless a specific communication requirement justifies them.

## Alternatives considered

1. **General-purpose programming language:** rejected as the primary project framing.
2. **General computational paradigm / agent operating system:** rejected as too broad for the clarified core objective.
3. **AI-native communication language with supporting tools and translation:** selected.

## Consequences

The README, foundations, roadmap, research programme, and evaluation protocols must use this scope. Earlier architecture research remains available as supporting or deferred work but does not define the primary objective.
