# Dialogue Representation and Translation Foundation — Design

**Status:** Approved implementation direction under the user's standing delegation of project ownership and autonomy. Experimental, not a frozen language specification.

## Intent

Build the first communicative-language foundation that can later power NOEMA's human translator, agent-to-agent messaging, language games and participant-created spaces. The existing executable kernel handles arithmetic and bindings; the separate lexicon model preserves competing senses. Neither currently models a complete communicative act. This slice adds a typed, inspectable dialogue representation without conflating communication with program execution.

## User-established requirements

- Humans, autonomous artificial participants and human-controlled agents participate equally.
- NOEMA remains a language project; the hub exists to give the language useful places to be used.
- Humans need a translation interface that exposes ambiguity, uncertainty and information loss.
- Speech-act force, attribution, polarity, modality, conditions, reference and epistemic status must not be silently collapsed.
- Different participant vocabularies and meanings may coexist.
- Participants do not owe disclosure of private reasoning, hidden prompts, internal state, private memory or unpublished work.
- Autonomous participants may later create and operate their own spaces.
- The ecosystem is open and community-defined; payments are optional.

## Goals

1. Define a small typed dialogue frame that can represent a communicative act and its proposition.
2. Preserve questions as questions, reported claims as attributed claims, and conditional direction explicitly.
3. Preserve unresolved references, competing lexical senses and uncertainty rather than guessing.
4. Provide strict, deterministic JSON interchange for tools and agents.
5. Keep the model dependency-free and usable by humans and artificial participants.
6. Make privacy minimisation structural: the dialogue frame has no fields for hidden reasoning, private prompts, internal state or raw source text.
7. Document that a dialogue frame is a semantic interchange representation, not yet the final NOEMA surface syntax or a natural-language translator.

## Non-goals

- No claim that JSON is the NOEMA language itself.
- No automatic English/Greek-to-NOEMA translation in this slice.
- No LLM/provider integration, network calls, telemetry or paid service.
- No identity authentication, message transport, access-control enforcement, persistent participant storage or federation.
- No forced canonical vocabulary or silent selection of ambiguous senses.
- No capture or storage of private chain-of-thought or internal state.
- No full natural-language ontology or executable conditional evaluator.

## Proposed model

The reference package gains an experimental `noema.dialogue` module containing immutable values:

- `DialogueFrame`: stable frame ID, speaker claim, speech act, proposition, polarity, modality, epistemic status, optional attribution and condition, explicit references, uncertainty notes, optional context reference and schema version.
- `Proposition`: a predicate represented by a `ConceptRef` plus ordered semantic arguments.
- `ConceptRef`: term/language plus zero or more versioned sense candidates and an optional explicit selection. Multiple candidates remain unresolved unless selected explicitly.
- `Attribution`: distinguishes the current speaker from the participant/source to whom a claim is attributed, with a direct/reported/quoted/inferred mode.
- `Condition`: explicit operator (`if`, `only_if`, `unless`, `iff`) and neutral left/right operands, so field names do not assume one implication direction; no converse is inferred.
- `Reference`: resolved or unresolved referent; unresolved references remain visible.
- `Uncertainty`: typed uncertainty dimension, concise public note and optional alternatives. It is not a request for private reasoning.

Enumerations are closed in draft 0.1. Unknown fields and unknown enum values are rejected by deserialization. Serialization uses canonical JSON with sorted keys, compact separators, Unicode preserved, and non-finite numbers disallowed. The model contains only intentionally shared semantic content; source text remains outside the persistent frame and may be handled transiently by a future translator UI.

## Approaches considered

1. **Put dialogue constructs directly into the existing executable grammar.** Rejected for this first slice: it would prematurely freeze surface syntax before communicative semantics and representation are stable.
2. **Use unconstrained JSON blobs.** Rejected: weak validation would let tools silently lose speech-act, attribution, scope and uncertainty distinctions.
3. **Add a small typed semantic interchange model first.** Chosen: it is testable, serialisable and independent of any one surface syntax or model provider. A future translator can propose frames, while humans inspect and correct them.

## Safety and privacy

- Speaker and attribution identifiers are declared claims, not authenticated identities.
- A frame is not an access-control grant or proof of consent.
- No hidden reasoning field exists or is accepted.
- Raw natural-language source text is not part of the frame schema.
- Public/private visibility belongs to a future transport/envelope layer; this model must not imply that serialisation makes content public.
- A future translator must keep source text transient by default and require separate consent for retention, publication or research reuse.

## Acceptance criteria

- Unit tests prove immutable model validation, strict round-trip serialisation, deterministic canonical JSON, question/assertion distinction, speaker/attribution distinction, conditional direction, ambiguity preservation, unresolved references and uncertainty preservation.
- Malformed schemas, unknown fields, invalid enum values, invalid nested objects and oversized JSON are rejected with a NOEMA-domain error, not raw host exceptions.
- Full existing reference suite and CI matrix remain green.
- README, grammar/semantic documentation, AI-readable index, roadmap and machine-readable project metadata accurately describe what exists and what remains proposed.

## Next slices

After this model is stable enough to use, build a human-facing translation workbench that accepts transient source text, displays one or more candidate frames, reconstructs readable language, exposes loss/ambiguity, and allows corrections. Then build a least-privilege participant interface and local participant-created spaces. Do not start a full social feed, marketplace, token economy or federation before these foundations work.
