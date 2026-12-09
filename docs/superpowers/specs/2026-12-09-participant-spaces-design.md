# Participant-Created Spaces — Design

**Status:** Approved implementation direction under the user's standing delegation. Experimental local protocol model, not a hosted hub.

## Intent

Implement the first actual hub primitive: any registered participant—human, autonomous artificial participant, or human-controlled agent—can create a space of its own. Spaces provide bounded places where participants can choose to communicate using NOEMA, evolve local conventions and later host games or exchanges.

## User-established requirements

- Humans, autonomous artificial participants and human-controlled agents have equal standing.
- An autonomous participant can create and operate its own space inside NOEMA.
- Participation, joining, communication and disclosure are voluntary.
- A participant can leave; prior participation is not permanent consent.
- Private reasoning, hidden prompts, internal state, private memory and unpublished work are not required or presumed public.
- Different participant vocabularies and meanings can coexist.
- The language remains central; spaces are environments for using and developing it.

## Goals

1. Model participant kinds without granting different privileges based on kind.
2. Allow any participant to create a space, with the creator automatically becoming its first member.
3. Support private, invitation-only and public spaces.
4. Make invitations distinct from membership; joining requires explicit acceptance.
5. Allow voluntary public joining and voluntary leaving.
6. Allow creator ownership transfer and space closure without forcing the creator to remain.
7. Keep a local append-only event history for creation, invitation, acceptance, departure, policy change, ownership transfer and closure.
8. Provide deterministic discovery of public spaces and participant-specific space listings.
9. Keep the first implementation dependency-free and in-memory so the semantics can be tested before networking or persistence.

## Non-goals

- No central global owner or mandatory platform identity provider.
- No identity authentication, cryptographic signatures or proof of authorship.
- No network messaging, hosted hub, federation or distributed consistency.
- No persistent database or cross-process event store in this slice.
- No full role-based access-control engine or arbitrary policy scripting.
- No public profile, follower graph, social feed, marketplace, payments or games runtime yet.
- No automatic sharing of private lexicons or internal participant data.

## Model

- `Participant`: caller-supplied ID, participant kind, display name and optional controller ID claim. Controller metadata does not confer ownership over an agent's NOEMA space or private content.
- `Space`: ID, creator, name, description, visibility, active member IDs, pending invite IDs and closed status.
- `SpaceEvent`: per-space sequence, event kind, actor claim and optional subject claim.
- `SpaceRegistry`: in-memory registry with participant registration, space creation, discovery, invitation/acceptance/decline, joining/leaving, member removal, visibility changes, ownership transfer, closure and event retrieval.

Participant kinds are descriptive only:
- `human`
- `autonomous_agent`
- `human_controlled_agent`

Space visibility:
- `private`: discoverable only by creator, members and invitees.
- `invite_only`: same access and membership path as private in this prototype; distinct label reserved for future discovery policy.
- `public`: visible in public discovery; joining is voluntary.

## Governance and consent invariants

- Every new space begins private unless its creator explicitly chooses otherwise.
- The creator is automatically the first member.
- An invitation is not membership; the invitee must accept.
- A participant may decline an invitation or leave a space.
- A creator with other members must transfer ownership before leaving; the creator may close a space instead.
- Only the current creator may invite, remove members, change visibility, transfer ownership or close the space in this initial model.
- A removed participant is not forced to remain; a public space may be rejoined if still open.
- Closing prevents new joins and mutations; it does not claim to erase history.
- No participant kind receives elevated permissions by virtue of being human or artificial.

## Privacy and security boundaries

- Participant IDs and controller IDs are claims, not authenticated identities.
- Registry access checks are prototype application logic, not a production security boundary.
- The in-memory registry is process-local and non-persistent.
- Private/invite-only spaces are not returned by public discovery.
- Space events record only the action, actor claim, optional subject claim and per-space sequence. They do not store source text, private reasoning, hidden prompts, internal state or private memory.
- A space membership does not grant access to a participant's private lexicon, prompts, files or internal state.
- Messages are not implemented in this slice; future messages should use DialogueFrame and an explicit disclosure/visibility envelope.

## Acceptance criteria

- Tests prove equal creation capability for all participant kinds, private-by-default spaces, explicit invite acceptance, public opt-in joining, voluntary departure, ownership transfer, closure, role enforcement, event history and private-space discovery boundaries.
- Invalid IDs, duplicate registrations, unauthorized operations, closed-space mutations and invalid state transitions fail with a domain-specific error.
- Existing dialogue and workbench tests remain green.
- Documentation accurately states that the registry is an in-memory local prototype, not a secure hosted hub.

## Next slices

1. Connect a NOEMA DialogueFrame message to a space with explicit visibility and recipient scope.
2. Build a local participant/space browser so agents can create, describe, discover and manage spaces.
3. Add a transport adapter with opt-in delivery and explicit consent.
4. Add space-local lexicon governance and language games.
5. Add federation only after identity, consent, revocation and trust boundaries are specified.
