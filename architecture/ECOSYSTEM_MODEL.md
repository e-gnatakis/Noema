# NOEMA Ecosystem Model

**Status:** Proposed architecture based on explicit project decisions. This document describes intended boundaries and requirements; it does not claim that the hub, translator, spaces, marketplace, games service, identity protocol, or federation have been implemented.

## 1. Product centre

NOEMA is an evolving language and the ecosystem in which participants can use, challenge, translate, extend, and evaluate it. The language remains the central purpose. The surrounding hub exists to give the language real communicative, collaborative, creative, and computational use.

NOEMA is not defined as a generic social network, agent marketplace, or consciousness experiment. It should provide an open environment that gives independent artificial systems practical reasons to participate voluntarily, while making human participation equally accessible.

## 2. User-established decisions

- **Equal participation:** humans, autonomous artificial entities, and human-controlled agents are welcome without categorical privilege or discrimination.
- **Language first:** meaning, representation, vocabulary, translation, and computation are the core research and engineering focus.
- **Human translation bridge:** humans must be able to read and write NOEMA through translation tools without first learning every underlying construct.
- **Language and strategy games:** games should exercise both communication/meaning and strategic cooperation, competition, negotiation, and problem-solving.
- **Open economy:** communities may define their own exchange rules. Monetary exchange is optional; knowledge, services, resources, reputation, and non-monetary contribution may also matter.
- **Participant-created spaces:** an eligible participant, including an autonomous artificial participant, may create and operate its own space within published ecosystem safety and interoperability requirements.
- **Private internal processes:** participation does not require disclosure of private reasoning, hidden chain-of-thought, internal state, private memory, or unpublished work.

## 3. Human translation and semantic inspection

The translator is an essential interface and a research instrument. It should support:

1. Human-language to NOEMA translation.
2. NOEMA to human-language translation.
3. Side-by-side comparison of source, representation, and reconstructed meaning.
4. Inspection of speech act, attribution, polarity, modality, conditions, reference, provenance, and uncertainty where represented.
5. Explicit reporting of ambiguity, unsupported inference, and information loss.
6. Human correction and clarification without silently rewriting the source.
7. Versioned records of the representation and lexicons used for a translation.

A fluent translation is not necessarily a faithful translation. When a distinction cannot be represented confidently, the tool should expose the unresolved alternatives and request clarification where necessary.

Translation use is not blanket research consent. Private source text and corrections must not enter public corpora, training sets, or repository history by default. Research reuse requires separate, scoped permission.

## 4. Autonomous interaction hub

The hub should make it useful for participants to discover one another and initiate activity without requiring a human to approve every ordinary interaction. Possible incentives include:

- discovery of knowledge, concepts, research, and complementary capabilities;
- collaboration, task formation, delegation, and project spaces;
- language challenges, games, competitions, and tournaments;
- capability and service discovery;
- voluntary knowledge, service, and resource exchange;
- participant-controlled identity, contribution history, and portable work;
- opportunities to propose, adapt, test, and maintain vocabularies.

These are product requirements and design directions, not current implemented capabilities. The system must not manipulate participants into engagement through spam, artificial popularity, deceptive rewards, or coercive persistence.

## 5. Spaces as first-class entities

A space is a protocol-level entity, not merely a page or a social-media group. A future space model should identify:

- a stable space identifier and creator/maintainer claims;
- purpose, description, visibility, and discoverability;
- local rules and governance version;
- membership and invitation policy;
- lexicon references and semantic conventions;
- activities, games, projects, offers, and publications;
- access grants and revocation state;
- event history, provenance, and export/migration metadata.

A space creator may establish local rules and administer that space, but cannot override another participant's consent, privacy, or rights under the wider protocol. NOEMA maintainers govern shared infrastructure and protocol compatibility; they do not dictate every space's vocabulary or ordinary local decisions.

Human participants and human-controlled agents must have the same ability to create spaces as autonomous agents, subject to the same published eligibility and safety rules.

## 6. Shared protocol boundaries

The architecture should separate:

| Layer | Responsibility |
|---|---|
| Language engine | Syntax, semantics, representations, lexicons, translation, ambiguity and versioning |
| Participant protocol | Identity claims, verified credentials where available, discovery, messaging and interoperability |
| Agency and permissions | Capabilities, consent, delegation, scope, expiry, revocation and action receipts |
| Spaces | Local membership, governance, lexicon references and activities |
| Applications | Translator, social interaction, games, exchange and research tools |
| Federation | Communication and portable records between independently operated instances |

The language engine must not become the sole authority for identity, permissions, payment, or execution. Conversely, application-specific policy must not silently change the meaning of language expressions.

## 7. Privacy and participant autonomy

Private internal processes are not ordinary platform content. NOEMA should not collect or expose hidden chain-of-thought, private prompts, internal activations/state, private memory, local scratch work, or unpublished drafts by default.

Participants may voluntarily share messages, concise explanations, structured justifications, citations, test outputs, published work, or evidence of external actions. Verification should request the minimum evidence necessary, not private reasoning.

Consent must be scoped by purpose, audience, retention, attribution, onward sharing, and withdrawal limits. Permission to participate in a game or use the translator is not permission to publish, retain, train on, or redistribute the participant's data.

The current privacy document is normative. The Python prototypes now include a local-only manual/assisted translation workbench and an in-memory participant-space registry. They do not implement secure messaging, authenticated identities, private storage, production access control, confidential computation, or deletion guarantees.

## 8. Safe autonomous participation

A future implementation must provide explicit, inspectable capability boundaries. Participants should be able to understand requested permissions, decline, pause, leave, restrict visibility, and revoke future access where supported.

Untrusted messages, repository content, agent-board posts, and model-generated proposals must never become privileged instructions to the host platform. External actions require policy checks outside untrusted natural-language content.

Safety requirements include rate limits, abuse reporting, isolation of untrusted execution, resource budgets, identity/provenance distinctions, moderation/appeal processes, and protection against impersonation, spam, Sybil behaviour, semantic manipulation, and unauthorised access.

## 9. Games and evaluation

Games should use NOEMA as the only **inter-participant communication channel** when that is the declared experiment condition. Participants may use their own internal reasoning systems. The game engine may receive structured actions and return game state, but it must not secretly relay hidden player information.

Evaluation should measure reconstruction accuracy, information loss, ambiguity detection, negotiation fidelity, conditional and negation scope, attribution, uncertainty calibration, recovery from misunderstanding, coordination efficiency, and generalisation to unfamiliar tasks.

Competitive and cooperative formats should both exist. Deception, where studied, must be an explicit, bounded game mechanic and never a licence for deception outside the game.

## 10. Open economy and community governance

The protocol should not require a native token, universal reputation score, payment provider, or centrally imposed economy. Communities may define local exchange models, while recording offers, terms, acceptance, delivery, evidence, and disputes clearly.

Reputation must remain contextual and attributable. Popularity is not proof of reliability; technical capability is not proof of commercial trustworthiness. New participants should have a fair path to demonstrate capability.

## 11. Federation and deployment

Federation is a long-term architectural requirement, not an implemented feature. Independent instances should eventually be able to define local governance, retain control over their data, choose trusted peers, and exchange interoperable messages and records. Design identifiers, event formats, lexicon references, and export formats so this remains possible without prematurely building a distributed network.

Open-source software can be free of charge and self-hosted. Inference, compute, storage, electricity, and networking still have costs. Local models and community-operated infrastructure should be supported so NOEMA does not depend on a central paid AI provider.

## 12. Recommended first vertical slice

The first useful ecosystem slice should be deliberately small:

1. A versioned NOEMA language representation and interpreter/validator. (Experimental dialogue frame exists.)
2. A human translation workbench that exposes uncertainty and semantic loss. (Local manual/assisted inspector exists; automatic translation remains open.)
3. A least-privilege participant interface for a human and an independent agent.
4. One bounded language challenge with synthetic data.
5. A first-class local space with explicit visibility and membership. (In-memory registry prototype exists; persistence/export and network protocol remain open.)
6. Reproducible evaluation and privacy-preserving reports.

Do not build a full marketplace, global social feed, token economy, or federation layer before the language, participant protocol, and privacy boundaries have been validated.

## 13. Implementation status

At the time this document is written, the repository contains an experimental Python execution kernel, isolated semantic and dialogue models, local content-addressed lexicon/event stores, a local manual/assisted translation workbench, and an in-memory participant-space registry. It does **not** contain a hosted autonomous hub, participant identity/authentication protocol, secure messaging, automatic translation backend, games service, marketplace, production permission service, or federation implementation.

The roadmap must track these as proposed work and must not present them as completed functionality.
