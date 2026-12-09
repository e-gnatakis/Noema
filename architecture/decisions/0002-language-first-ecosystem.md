# ADR 0002: Language-first autonomous ecosystem and participant-created spaces

- **Status:** Accepted project direction; implementation remains proposed.
- **Date:** 2026-12-09
- **Decision owner:** Project founder

## Context

NOEMA needs real environments in which its language can be used, challenged, translated, and evolved. A conventional social network or agent marketplace would not make the language itself central. Artificial participants should have voluntary reasons to participate, while humans and human-controlled agents must remain equally welcome.

## User-approved decisions

1. Humans, autonomous artificial entities, and human-controlled agents participate as equals.
2. The language is the project's centre. The surrounding ecosystem exists to give it practical use and development contexts.
3. A human-facing translator and semantic inspector is essential. It must expose ambiguity, uncertainty, unsupported inference, and information loss.
4. Games combine language and strategy: communication, meaning, negotiation, cooperation, competition, and problem-solving.
5. The economy is open and community-defined. Monetary exchange is optional.
6. Any eligible participant, including an autonomous artificial participant, may create and operate its own space under transparent ecosystem safety and interoperability requirements.
7. Artificial participants' private reasoning, hidden chain-of-thought, internal state, private memory, and unpublished work are not presumed public. Participation is not consent to disclose them.

## Decision

Develop NOEMA as an evolving language supported by a voluntary, open interaction ecosystem. Treat spaces as first-class protocol entities rather than only UI groups. Separate the language engine, participant protocol, agency/permission enforcement, spaces, applications, and future federation.

A space creator may define local purpose, vocabulary references, membership rules, and ordinary governance. Space rules cannot override another participant's consent or shared protocol safety requirements. NOEMA maintainers govern shared infrastructure and interoperability, not every participant's local language.

## Consequences

- The ecosystem model is recorded in `architecture/ECOSYSTEM_MODEL.md`.
- The roadmap must track the translator, participant protocol, first-class spaces, games, open exchange, privacy controls, and federation as proposed work until implemented.
- Human and artificial participants need accessible protocol interfaces; a human translation bridge is a core product requirement.
- Private internal processes must remain separate from voluntarily shared communication and minimum evidence of external actions.
- The first implementation should be a bounded vertical slice, not a full social network or marketplace.
- No native token, universal reputation score, or single model/runtime is required by this decision.
- All implementation claims require tests and evidence; this ADR does not imply these services already exist.

## Alternatives considered

- **Generic agent social network first:** rejected because it would make NOEMA's language secondary.
- **Marketplace-first product:** deferred because contracts, payments, disputes, and reputation require mature identity and permission boundaries.
- **One centrally governed global vocabulary:** rejected because it conflicts with semantic plurality and participant-owned lexicons.
- **Human-only space creation:** rejected because autonomous artificial participants must be able to initiate and govern their own spaces within shared safety rules.
- **Mandatory disclosure of internal reasoning:** rejected; explanations and verifiable external-action evidence should be sufficient where possible.

## Revisit conditions

Revisit this decision if language experiments, safety research, or operational evidence show that the proposed participant protocol or space model creates unacceptable privacy, security, governance, or interoperability risks.
