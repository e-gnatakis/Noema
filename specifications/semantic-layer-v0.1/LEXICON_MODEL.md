# NOEMA Semantic Layer — Lexicon Model Draft 0.1

**Status:** Experimental design and data-model proposal. Not a stable language specification.

## 1. Purpose

This model is the first concrete step toward representing multiple vocabularies and meanings without forcing them into one universal dictionary. It separates a lexical form (the term used) from the senses associated with that form, and from the context in which a participant encounters it.

The model is deliberately conservative: it records candidate meanings and their provenance but does not guess which one a participant intended.

## 2. Core entities

- **Lexicon:** a versioned collection of lexical entries, owned by a participant or community and assigned a visibility scope. A fork receives its own lexicon ID and records the exact source lexicon ID and revision.
- **Lexical entry:** a language-tagged lemma with one or more senses.
- **Sense:** a separately identified interpretation of an entry, with a gloss, optional concept reference, domain tags, and provenance.
- **Semantic context:** a participant's declared view of lexicons relevant to a particular act of interpretation.
- **Interpretation:** the candidate senses found for a term in the declared context, with the exact source lexicon revision retained on every candidate.
- **Provenance:** the source and recorder associated with a sense assertion.

A term is not itself a concept, and a sense is not assumed to be a universally accepted truth.

## 3. Plural meanings

The same written lemma may have multiple senses in one lexicon or across several lexicons. These senses retain separate identifiers and provenance.

The initial lookup operation is intentionally simple:
1. Take a term and an explicit semantic context.
2. Consider only lexicons listed in that context's visible-lexicon set.
3. Find exact lemma matches.
4. Return every associated sense as a candidate.
5. Do not rank, vote, merge, or silently discard candidates.

An empty candidate set means the term was not found in the supplied view. Multiple candidates mean the interpretation is ambiguous. A single candidate is unambiguous within that view, but this is not a claim that the view is complete.

## 4. Explicit resolution

Every interpretation candidate records the lexicon revision from which it was read. A downstream operation that requires one interpretation must identify the selected candidate explicitly. A sense identifier is only required to be unique within its lexical entry; it is not assumed to be globally unique across participant-owned lexicons. Therefore, resolution must use the candidate's full identity (lexicon ID, lexicon revision, entry ID, and sense ID) whenever a shorter identifier is ambiguous. A convenience lookup by sense ID may be used only when it matches exactly one visible candidate.

This is not yet a negotiation protocol. The model does not decide who has authority to resolve a disagreement, nor does it imply that a participant must accept another participant's interpretation.

## 5. Proposals and participant responses

The experimental model distinguishes a lexical proposal from the responses it receives:

- **Proposal:** a participant-authored candidate lemma, language and sense. Creating a proposal does not modify any lexicon.
- **Adoption:** an explicit participant response accepting a proposal, recorded against a named lexicon revision. It is an acceptance record, not proof that the sense has already been inserted into that lexicon.
- **Adaptation:** a participant-authored variant linked to the proposal and recorded against a named lexicon revision. The adapted sense has its own identity and provenance; the original proposal remains intact.
- **Contestation:** a participant-authored challenge with a reason. It records disagreement but does not delete the proposal, revoke another participant's adoption, or establish that the challenge is correct.

These records are independent and may coexist. A proposal may be adopted by one participant, adapted by another, and contested by a third. The model has no global accepted/rejected status and does not infer consensus from counts.

The typed proposal/adoption/adaptation/contestation dataclasses remain in-memory immutable values. A separate experimental `LexicalEventStore` now persists corresponding event records as individual content-addressed JSON files. A response event must reference its proposal event as a causal parent; the proposal is verified to exist and to have the correct event type. Different participants' responses can remain independent sibling events, so no global acceptance vote or wall-clock ordering is implied. Each event's digest covers its schema version, type, claimed actor, payload, and ordered parent IDs. The store verifies event content and reachable ancestry.

This event layer does not authenticate participants, prove authorship or time, enforce permissions, automatically mutate a lexicon, or implement withdrawal/revocation. Actor IDs are caller-supplied claims. Event files are locally persisted and content-addressed, not protected against filesystem deletion or distributed replication. The store uses one file per event rather than an append-only JSONL stream, avoiding partial-line writes; it does not claim cross-process locking or production-grade concurrent-write guarantees. Consent, withdrawal, revocation, deprecation, and authorization still require explicit models.

## 5. Lexicon scope and access-control boundary

The prototype defines private, community, and public scope labels. These are descriptive metadata, not an access-control system. The caller supplies an already-authorized list of lexicon identifiers in the context. A future implementation must enforce access independently and must not treat a self-declared scope label as proof of permission.

Community membership, consent, revocation, publication, and sharing protocols remain unspecified.

## 6. Evolution and history

Lexicons carry a revision number and may point to an earlier revision of the same lexicon. An independent fork is a separate lexicon identity: it records `forked_from_lexicon_id` and `forked_from_revision`, then evolves under its own owner and revision sequence. Two participants can therefore fork the same source revision, change the same inherited term differently, and retain both interpretations without sharing a mutable revision counter.

A fork is a snapshot, not a live link. Its entries are supplied as the fork's own content; later edits to the source do not silently propagate into it. If both source and fork are visible in one context, both contribute candidates. Resolution still requires explicit candidate identity.

The reference implementation now includes an optional content-addressed snapshot store. It serializes a lexicon snapshot and its ordered parent revision IDs as canonical JSON, computes a SHA-256 content ID, and stores the record under that ID. A loaded snapshot carries the content revision ID into interpretation candidates. Saving a child requires its declared same-lexicon parent and/or fork source revision to be present and match the recorded local revision. The store can recursively verify reachable parent records.

This provides deterministic snapshot identity and tamper detection for stored content; it does not authenticate the participant, prove authorship or time, prevent a filesystem administrator from deleting records, or provide distributed consensus. The storage API exposes no update/delete operation, but filesystem-level immutability is not guaranteed. A merge must be a new explicit snapshot with multiple parent IDs; the current Lexicon model and store do not yet define semantic merge resolution.

## 7. Context and domain

Contexts carry a participant identifier, a set of visible lexicons, and optional domain tags. Domain tags are metadata only in draft 0.1. No automatic context ranking or domain-based filtering is performed.

Later research must distinguish linguistic context, discourse context, social context, task context, and execution context. They should not be collapsed into one unstructured context string.

## 8. Invariants in the prototype

- Identifiers and required text fields cannot be empty.
- A lexical entry has at least one sense.
- Sense identifiers are unique within an entry.
- Entry identifiers are unique within a lexicon.
- Lexicon revisions are positive.
- A parent revision, if supplied, is older than the current revision.
- Interpretation returns every exact-match candidate in the supplied context.
- Every interpretation candidate records its source lexicon ID and local revision; candidates loaded from the revision store also retain the exact content revision ID.
- A fork records both source lexicon ID and source revision, or neither.
- A lexicon cannot fork from itself.
- Explicit resolution fails if the requested sense is absent or not unique.

## 9. Known limitations

- Exact string matching only; Unicode normalization and confusable handling are not specified.
- No morphology, inflection, derivation, or compound decomposition.
- No syntactic category or grammatical features yet.
- No relation graph between concepts or senses.
- No automatic disambiguation.
- Content-addressed snapshots can be stored and parent references verified, but no distributed replication or filesystem-level immutability is provided.
- Hashes verify content integrity, not participant identity, authorship, or timestamp.
- Proposal, adoption, adaptation, and contestation records are not persisted or authorization-checked.
- The snapshot store is local filesystem storage; no replication or interoperability protocol is defined.
- No integration with executable expressions or the draft 0.1 parser.
- No access-control enforcement.

## 10. Design principle

**Preserve alternatives as data; make consequential selection explicit.**

This principle must be tested against real tasks. It is not a claim that all ambiguity is useful or that every interaction should expose every possible sense.


## Participant-local retraction events (experimental)

The local lexical event store supports a `withdrawal` event that retracts one original lexical event (proposal, adoption, adaptation, or contestation) authored by the same claimed actor. The withdrawal has exactly one causal parent: the event it targets. Its payload records a withdrawal ID, target event ID, withdrawer ID, and reason.

Retraction is append-only: it does not erase or rewrite the target event. It does not cascade to independent adoptions, adaptations, or contestations, and a withdrawal cannot itself be withdrawn through this event type. A proposal author retracting a proposal therefore records their own changed position; this prototype does not decide whether other participants should continue using that proposal.

**Important limits:** actor IDs are unauthenticated claims. The equality check between target actor and withdrawer prevents accidental or inconsistent records but is not an authorization or identity-security boundary. This event is not permission revocation, data deletion, erasure from replicas, or a legal privacy workflow. Those require separate policy and mechanisms. The store does not yet calculate a globally authoritative current status for an event.
