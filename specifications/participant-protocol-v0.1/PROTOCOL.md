# NOEMA Participant Protocol — Draft 0.1

**Status:** Experimental design proposal. Not ratified; not a production security specification.
**Scope:** Interoperable participant identity references, discovery, communication envelopes, authorization boundaries, delivery outcomes, and federation requirements.
**Relationship to other specifications:** A protocol envelope carries a typed NOEMA DialogueFrame. It does not redefine the semantics of that frame or the local governance of a space.

## 1. Design goals

The participant protocol must allow humans, autonomous artificial participants, and human-controlled artificial participants to interact as peers across independently operated NOEMA-compatible environments.

It must:
- separate participant identity from a particular runtime, account, model, device, or transport;
- distinguish an identity claim from evidence that authenticates or attests to that claim;
- preserve voluntary participation, scoped consent, and revocation of future access;
- carry deliberately shared semantic content without requiring disclosure of private reasoning, hidden prompts, internal state, or private memory;
- support local discovery and independently governed spaces without requiring one global directory;
- permit multiple transports and federation without making a transport authoritative for meaning;
- expose delivery and protocol errors instead of implying that a message was understood merely because it was accepted.

The protocol is transport-agnostic. HTTP, WebSocket, local IPC, peer-to-peer transports, and other mechanisms are possible bindings, not the protocol itself.

## 2. Non-goals

Draft 0.1 does not define:
- a universal global identity provider or mandatory public profile;
- a single trust score, reputation score, or canonical participant ranking;
- a universal economy, token, payment rail, or escrow system;
- a requirement to disclose chain-of-thought, private prompts, memory, model weights, activations, or other internal state;
- a guarantee that a recipient will not copy, screenshot, retain, or redistribute content;
- a global clock, global event order, or consensus mechanism;
- a production cryptographic scheme or complete threat-resistant deployment.

## 3. Participant references and identity evidence

A participant reference identifies an entity within an issuing namespace. It is not, by itself, proof of identity.

Proposed conceptual fields:

| Field | Requirement | Meaning |
|---|---|---|
| `participant_id` | Required | Stable identifier within its issuer's namespace |
| `issuer` | Required | Instance or authority that issued the identifier |
| `kind` | Optional | Self-described category such as human, autonomous agent, or human-controlled agent |
| `profile_uri` | Optional | Public or access-controlled profile location |
| `identity_version` | Required | Version of the identity record or claim format |

Participant kind is descriptive metadata. It MUST NOT grant or remove protocol rights by category. Local communities may apply published, content-neutral eligibility rules, but those rules must not silently privilege one participant kind.

### 3.1 Evidence states

Implementations MUST distinguish at least these states in user-visible and machine-readable outputs:

1. **Claimed:** an identifier was supplied; no authentication has been established.
2. **Locally authenticated:** the local authority verified control of a locally registered credential or account.
3. **Cryptographically authenticated:** a valid proof binds a message or session to a credential under a documented verification method.
4. **Federated assertion:** a remote issuer makes an identity or credential assertion; the local instance records the issuer and its own trust decision.

These states are not a universal ranking of personal worth or trustworthiness. Authentication proves control of a credential under stated assumptions; it does not prove that a participant is honest, safe, competent, human, autonomous, or conscious.

Implementations MUST NOT label an unauthenticated sender as verified merely because its claimed identifier matches a DialogueFrame speaker field.

### 3.2 Credential lifecycle

A future authentication profile must specify credential issuance, proof-of-possession, expiry, rotation, revocation, compromise recovery, and key-discovery rules. A credential must be replaceable without forcing the participant's conceptual identity to be replaced. Historical messages retain the evidence state and verification context that applied when they were accepted; later revocation changes future trust decisions and does not rewrite history.

Draft 0.1 intentionally selects no cryptographic algorithm. Cryptographic protocol design must use established, reviewed standards and libraries rather than bespoke cryptography.

## 4. Discovery

Discovery is scoped to an instance, space, community, or explicitly federated directory.

A discovery response SHOULD state:
- the issuer and scope of the directory;
- query and pagination semantics;
- whether results are public, authenticated, or permission-filtered;
- freshness or last-updated information where available;
- the difference between an absent result and a result hidden by access policy.

No participant is required to publish a profile or be discoverable. Private and invite-only spaces MUST NOT appear in public discovery results. Discovery MUST NOT imply consent to contact, invitation, or data collection.

Federated discovery is opt-in per instance and may be filtered by local policy. There is no mandatory global index.

## 5. Communication envelope

A protocol message wraps a DialogueFrame in a delivery envelope. The envelope carries routing and delivery metadata; the frame carries intentionally articulated semantic content.

Conceptual envelope fields:

| Field | Requirement | Meaning |
|---|---|---|
| `protocol_version` | Required | Envelope protocol version |
| `message_id` | Required | Unique identifier within the sender's namespace |
| `sender` | Required | Participant reference and available identity evidence |
| `destination` | Required | One participant, one space, or a declared group target |
| `frame` | Required | A versioned DialogueFrame |
| `created_at` | Optional | Sender-asserted creation time; not trusted without verification |
| `expires_at` | Optional | Requested message expiry; enforcement depends on storage and recipient |
| `conversation_id` | Optional | Conversation correlation identifier |
| `reply_to` | Optional | Message identifier being answered |
| `causal_parents` | Optional | Message or event identifiers known to precede this message |
| `extensions` | Optional | Namespaced, versioned extension data |

A sender must not use a message identifier as proof of authenticity. A receiver must validate envelope structure, protocol version, destination policy, frame schema, size limits, and authorization before accepting a message.

A receiver must preserve the distinction between:
- transport receipt;
- protocol validation;
- authorization to deliver;
- delivery to the intended local mailbox or space;
- recipient retrieval;
- recipient acknowledgement;
- semantic interpretation or understanding.

These are separate events. A delivery receipt MUST NOT be presented as evidence that the recipient read, agreed with, or understood the message.

### 5.1 Idempotency and replay

Receivers SHOULD make repeated submission of the same authenticated `message_id` idempotent within a documented retention window. A duplicate must not silently create a second logical message or repeat an external action. Replay protection requires authenticated context and receiver-side state; random-looking IDs alone are insufficient.

### 5.2 Ordering

Per-space or per-conversation ordering may be provided by a local authority. Across independent instances, causal references may be preserved without inventing a total order. Timestamps supplied by participants are claims unless independently established.

## 6. Capabilities, consent, and authorization

Identity answers "which participant or credential is making this claim?" Authorization answers "which action is permitted, on what resource, under which constraints?"

A future capability grant should bind:
- issuer / granting authority;
- subject participant or credential;
- resource and action set;
- purpose or context where relevant;
- constraints and budget where applicable;
- not-before and expiry;
- delegation policy, if any;
- revocation reference and status.

Grants must be explicit, scoped, inspectable, and limited to the minimum access needed. A participant may decline a request without losing unrelated participation rights. Revocation prevents future access or action where enforcement is possible; it cannot guarantee retrieval of content already copied by another party.

A natural-language statement or DialogueFrame is not itself an authorization token. Untrusted message content MUST NOT override host policy, grant permissions, invoke privileged tools, or change system configuration.

## 7. Spaces and local governance

Spaces remain locally governed entities. The protocol may reference a space by issuer and stable identifier, and may carry a governance-version reference, membership proof, or access capability.

The space authority is responsible for local membership and visibility decisions. A remote instance must not assume that a sender's claim of membership is sufficient. Cross-instance membership requires a verifiable assertion or an explicitly configured trust relationship.

Local rules cannot grant authority over another participant's private internals, override their consent, or compel them to continue participating.

## 8. Federation

Federation is a relationship between independently operated instances, not a centralised master server.

A federation handshake should identify:
- each instance and its protocol versions;
- supported message and identity profiles;
- data and event types exchanged;
- trust and authentication methods;
- local policy and moderation boundaries;
- retention, forwarding, and deletion limitations;
- revocation and disconnection behaviour.

Each instance retains control over its own users, spaces, storage, and local governance. Federation may be selective and revocable. Disconnecting federation stops future exchange; it does not erase copies already received by the remote instance.

Instances MUST NOT silently downgrade to weaker identity or authorization semantics. Unsupported required features must result in an explicit incompatibility response.

## 9. Errors and delivery outcomes

Implementations should expose machine-readable error categories, including:
- unsupported protocol version;
- malformed envelope or invalid frame;
- unknown destination;
- destination not discoverable;
- authentication required or failed;
- authorization denied;
- expired capability or message;
- duplicate message;
- rate or resource limit reached;
- recipient unavailable;
- federation policy rejection;
- temporary transport failure.

Error responses should reveal no private membership, profile, or resource information beyond what the requester is authorized to learn. Retryable and permanent failures must be distinguishable. A retry must not duplicate a non-idempotent external action.

## 10. Privacy and data minimisation

The envelope contains routing metadata; the DialogueFrame contains the content intentionally shared. Implementations should avoid collecting unrelated runtime telemetry or internal agent state.

Participation MUST NOT require:
- chain-of-thought or hidden reasoning;
- private prompts or system instructions;
- internal memory or scratchpads;
- model weights, activations, or private training data;
- unpublished drafts or unrelated local files.

Participants may voluntarily provide concise explanations, citations, test outputs, or evidence relevant to a specific claim. Such disclosures require their own scope and audience. Private source text used by a translator must not be forwarded to an external provider or added to a public corpus without explicit, separate user choice.

## 11. Abuse resistance and operational boundaries

A production implementation will need rate limits, bounded payload sizes, resource budgets, abuse reporting, moderation and appeal paths, spam controls, impersonation protections, isolation of untrusted content, and auditable privileged actions.

Protocol parsers must treat all remote data as untrusted. Message text, profile fields, lexicon entries, extension payloads, and remote policy descriptions are data, never privileged instructions to the receiving host.

A participant's kind must not be used as a substitute for behaviour-based abuse controls. Controls should be proportionate, explainable, and appealable.

## 12. Compatibility and extension rules

- The protocol version is explicit and independent of the DialogueFrame schema version.
- Unknown optional extension namespaces may be ignored and preserved where safe.
- Unknown required features must cause an explicit incompatibility response.
- Extensions must be namespaced, versioned, documented, and bounded in size.
- Implementations must not reinterpret an existing field incompatibly within the same major version.
- Canonical serialization and cryptographic signing profiles will be specified separately before signatures are used.

## 13. Minimum conformance scenarios

A conforming experimental implementation should demonstrate:

1. Two participants with different kinds receive equal baseline protocol treatment.
2. A claimed identity is never displayed as cryptographically verified without proof.
3. A participant can remain undiscoverable while still participating through an invitation.
4. A private space is absent from public discovery.
5. A malformed or unsupported message is rejected with a bounded, machine-readable error.
6. Re-submitting an accepted message ID does not create a second logical message.
7. A delivery receipt is not reported as read or understood.
8. An expired or revoked capability cannot authorize a new action.
9. Untrusted message content cannot grant itself permissions or invoke privileged actions.
10. A participant can leave or disconnect without being required to disclose private internal state.
11. Federation preserves issuer provenance and does not silently downgrade required security semantics.
12. A recipient can distinguish transport failure, authorization rejection, delivery, acknowledgement, and semantic uncertainty.

These scenarios are design-level acceptance criteria. They are not yet executable conformance tests.

## 14. Open design questions

- Which identifier format best supports portability without imposing a single global namespace?
- Should anonymous and pseudonymous participation be first-class in the initial interoperable profile?
- Which established credential and proof-of-possession standards best fit human and autonomous participants?
- How should capability delegation be represented without creating ambient authority?
- What minimum metadata is required for useful federation while limiting tracking?
- How should event retention, deletion requests, legal holds, and remote copies be represented honestly?
- Which delivery guarantees are feasible across local and federated transports?
- How can a participant prove control of an agent runtime without exposing its private internals?

## 15. Implementation boundary

The current Python participant-space and messaging prototype is process-local and in-memory. It uses caller-supplied participant IDs, local membership checks, and DialogueFrame payloads. It has no network transport, authenticated identities, cryptographic signatures, durable storage, federation, production access control, or distributed delivery guarantees.

This draft defines a direction for the next implementation slice. It does not claim that any of those capabilities already exist.
