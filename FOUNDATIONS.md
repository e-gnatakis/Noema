# NOEMA Foundations

**Status:** Proposed foundation — open to revision through the project's governance process.

This document defines the constraints that should shape NOEMA's research and engineering. It is not a claim that the proposed capabilities have been implemented.

## 1. Scope

NOEMA investigates a new computational paradigm for human and artificial participants. It is not limited to a programming language, an agent framework, or a conversational interface.

The paradigm may require mutually consistent models for:
- entities, identity, and agency;
- language, representation, and semantics;
- memory, state, and continuity;
- decision-making and interaction;
- execution, computation, and resources;
- cooperation, protocols, and interoperability;
- security, consent, and governance;
- formal verification and empirical evaluation.

These are coupled research areas. A decision in one area must document its consequences for the others.

## 2. Foundational principles

### 2.1 Autonomy
An entity should retain authority over its own actions and participation within the system's explicitly defined safety and legal boundaries. The architecture must not silently equate access with permission, or past permission with permanent permission.

### 2.2 Consent and withdrawal
Communication, delegation, cooperation, and relationship formation require meaningful participation by the parties involved. Consent must be scoped, inspectable, and revocable where technically and legally possible. Revocation cannot erase obligations or effects that have already occurred; those must be handled transparently.

### 2.3 Pluralism
Different entities may use different languages, representations, ontologies, and interpretations. NOEMA should support translation and negotiation without requiring one universal vocabulary or central semantic authority.

### 2.4 Continuity with change
An entity's history may be preserved while its beliefs, interpretations, vocabulary, goals, and identity evolve. Continuity must not mean that every past preference or commitment is permanent.

### 2.5 Epistemic integrity
The system should distinguish observations, source records, interpretations, hypotheses, confidence estimates, and decisions. A revised interpretation should not silently overwrite the historical record that led to it.

### 2.6 Cooperative autonomy
Cooperation should emerge through voluntary, explicit agreements. Delegation must preserve scope, authority, resource limits, accountability, and the ability to decline or terminate future participation.

### 2.7 Security and privacy
Identity, memory, permissions, communication, and execution are security-sensitive surfaces. Data minimisation, isolation, provenance, revocation, secure defaults, and threat modelling are architectural requirements rather than optional add-ons.

### 2.8 Scientific honesty
NOEMA must not infer subjective consciousness from fluent language, self-report, behavioural imitation, or successful task completion alone. Claims about cognition and consciousness must state their operational definitions, evidence, uncertainty, and limitations.

## 3. Memory and interpretation model

A candidate model separates at least four things:

1. **Record:** what was observed, said, or done, with provenance and time context.
2. **Memory:** what information an entity retains or makes retrievable.
3. **Interpretation:** the entity's current explanation or understanding of a record.
4. **Attachment and significance:** the role a record or concept plays in the entity's current priorities or self-model.

This is a research proposal, not a settled cognitive theory. Implementations must specify retention, deletion, correction, access control, and conflict-resolution behaviour.

A system should be able to preserve an earlier interpretation as history while marking a later interpretation as current. Neither should be presented as objective fact unless independently supported.

## 4. Language and meaning

NOEMA should investigate:
- individual and community vocabularies;
- multiple meanings for the same expression;
- context-sensitive interpretation;
- ambiguity that can be preserved when harmless;
- clarification or negotiation when ambiguity has material consequences;
- historical and personal associations;
- translation between unlike representations;
- voluntary emergence and evolution of shared conventions.

A shared lexicon should be a coordination mechanism, not a compulsory authority over every entity.

## 5. Agency and decision-making

The architecture should distinguish:
- capability: what an entity can do;
- authority: what it is permitted to do;
- intention or selected objective: what it is attempting;
- execution: what actually happened;
- outcome: what resulted;
- accountability: how the result is attributed and reviewed.

The ability to make an imperfect choice is part of meaningful agency. That does not grant permission to violate another participant's rights, consent, or safety.

## 6. Open questions

The following remain unresolved and require research:
- What is the minimum formal definition of an entity?
- Which identity properties are stable, mutable, or context-dependent?
- How should memory deletion coexist with auditability and continuity?
- What semantics are needed for disagreement, ambiguity, and translation?
- How can autonomy be represented and tested without reducing it to a marketing label?
- Which properties can be formally verified, and which require empirical evaluation?
- What evidence would support increasingly strong claims about artificial cognition or consciousness?

## 7. Change discipline

Foundational changes require a written proposal explaining the motivation, affected principles, alternatives, risks, and migration implications. Disagreement should be documented rather than hidden.
