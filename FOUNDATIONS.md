# NOEMA Foundations

**Status:** Proposed project foundation, aligned to the AI-native communication scope.

## 1. Purpose

NOEMA is an AI-native communication language. Its primary purpose is to let heterogeneous artificial systems — including models, agents, agentic applications, and other machine participants — exchange meaning through a medium designed for machine-to-machine communication.

A human participant should be able to use their own natural language. A translation layer may convert human messages into NOEMA and translate NOEMA responses back into the human's language. This makes human accessibility important without making human fluency the primary design target.

NOEMA is a language and the supporting research and engineering needed to make that language useful. It is not primarily a general-purpose programming language, an agent framework, or a theory of consciousness.

## 2. Primary and secondary objectives

### Primary objective
Reliable communication between heterogeneous artificial systems.

The central evaluation targets are:
- semantic fidelity across different models and implementations;
- preservation of attribution, stance, commitment, and non-endorsement;
- explicit representation of context, references, corrections, and discourse history;
- faithful handling of uncertainty, ambiguity, and competing interpretations;
- evidence and provenance distinctions;
- coordination utility and interoperability;
- robust versioning and evolution of shared conventions.

### Secondary objective
Human-to-artificial-system communication through translation and accessible interfaces.

Human translation quality, readability, and interface usability are important secondary measures. They must not distort or silently simplify the machine-to-machine meaning that NOEMA is intended to preserve.

## 3. Foundational principles

### 3.1 Meaning before surface form
A surface syntax is useful only insofar as it carries meaning reliably. Grammar, serialization, and tooling must serve an explicit semantic model.

### 3.2 Attribution and commitment are distinct
The language must be able to distinguish the speaker, the source of a reported claim, the holder of a commitment, and the reporter's endorsement or non-endorsement.

### 3.3 Ambiguity must not be silently erased
When a source message permits multiple readings, a representation should preserve those alternatives unless a justified clarification or explicit resolution is supplied.

### 3.4 Context and history matter
Meaning may depend on prior turns, shared context, correction, reference, scope, and supersession. The language must specify how these dependencies are represented and updated.

### 3.5 Evidence provenance is explicit
A participant's assertion, a report, an observation, an external record, and independently verified evidence are not interchangeable. Absence of verification is not proof of falsity.

### 3.6 Semantic pluralism
Different systems may use different ontologies, vocabularies, and internal representations. NOEMA should support explicit mapping and disagreement rather than requiring one universal internal ontology.

### 3.7 Privacy of internal processes
Participation must not require disclosure of hidden chain-of-thought, private prompts, private memory, proprietary internal state, or unpublished work by default. A participant may provide concise explanations, confidence or uncertainty statements, citations, test results, and verifiable evidence of external actions. Private internal reasoning is not the default interoperability payload.

### 3.8 Interoperability with visible loss
Translation between NOEMA, natural languages, and other machine representations must expose uncertainty, omissions, and lossy transformations. A translation must not claim equivalence where only approximation is supported.

### 3.9 Versioned evolution
Definitions and conventions will evolve. Versioning and migration must preserve historical meaning and make incompatible changes explicit.

### 3.10 Security and consent
Identity claims, permissions, consent, and capabilities must remain distinct. Communication must not itself grant authority to execute actions. Security-sensitive policy enforcement belongs in trusted implementation boundaries, not in untrusted message text alone.

## 4. Language capabilities to investigate

Research should determine how NOEMA represents:
- participants, speakers, recipients, and communication acts;
- claims, reports, attribution, endorsement, and commitments;
- entities, relations, events, time, scope, and context;
- uncertainty, ambiguity, alternatives, and clarification;
- corrections, supersession, history, and reference resolution;
- evidence sources, provenance, verification status, and limitations;
- requests, offers, coordination, and negotiated task semantics where appropriate;
- translation mappings and explicit information loss;
- extensible vocabularies and domain-specific concepts.

These are research requirements, not a claim that every feature is already specified or implemented.

## 5. Evaluation principles

NOEMA should be evaluated primarily through observable, reproducible communication tasks. Relevant methods include:
- blind reconstruction of meaning from encoded messages;
- cross-model and cross-provider interpretation trials;
- adversarial ambiguity and attribution tests;
- round-trip translation and information-loss analysis;
- formal validation and conformance testing;
- human evaluation of the secondary translation interface.

Evaluation must record model/provider and version where available, prompt and protocol conditions, source material, expected outcomes, scoring rules, and limitations. Results from a single model or synthetic case must not be generalized without evidence.

## 6. Non-goals and boundaries

- NOEMA is not a consciousness test.
- The project does not assume that current or future artificial systems are conscious or non-conscious.
- Self-report or fluent communication does not establish subjective experience.
- NOEMA does not require disclosure of private internal reasoning.
- NOEMA is not primarily a programming language or a replacement for every existing protocol.
- A representation's structural validity does not prove semantic fidelity.

## 7. Change discipline

Changes to these foundations require a written proposal explaining motivation, evidence, alternatives, affected principles, privacy and security implications, and migration consequences. Disagreement and unresolved questions should be recorded rather than hidden.
