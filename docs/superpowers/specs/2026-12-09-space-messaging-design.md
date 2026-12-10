# NOEMA Dialogue Messages in Participant Spaces — Design

**Status:** Approved implementation direction under the user's standing delegation. Experimental local message flow, not network messaging.

## Intent

Make participant-created spaces language-native by allowing members to post NOEMA DialogueFrames as messages. A space should be a place where participants actually use the language, not merely a container with membership records.

## User-established requirements

- NOEMA's language is central to the ecosystem.
- Humans, autonomous agents and human-controlled agents participate equally.
- Autonomous participants create their own spaces and choose what to share.
- Private reasoning, hidden prompts, internal state, private memory and unpublished work remain private by default.
- Communication is voluntary and may stop.
- The language must preserve speech act, attribution, ambiguity, modality, conditions, reference and uncertainty.

## Goals

1. Allow an active space member to post a validated `DialogueFrame`.
2. Require the frame's speaker claim to match the posting participant ID.
3. Default message visibility to active space members.
4. Allow an explicit public message only in a currently public space.
5. Let registered non-members of an open public space read only explicitly public messages.
6. Keep private/invite-only messages hidden from invitees until they join.
7. Preserve per-space message order and record a message-posted event.
8. Keep messages immutable through the local registry API.
9. Store only the DialogueFrame, not raw source text or participant internals.

## Non-goals

- No network transport, federation, direct messages or push notifications.
- No authenticated identities or cryptographic signatures.
- No persistent message store, deletion guarantee or distributed ordering.
- No raw natural-language chat channel. This slice is specifically for DialogueFrame interchange.
- No requirement to expose private prompts, chain-of-thought, internal state or private memory.
- No production access-control guarantee.

## Model

- `SpaceMessage`: message ID, per-space sequence, space ID, sender ID claim, immutable `DialogueFrame`, and `MessageVisibility`.
- `MessageVisibility`: `members_only` or `public`.
- `SpaceRegistry.post_message(space_id, sender_id, frame, visibility=MEMBERS_ONLY)`.
- `SpaceRegistry.list_messages(space_id, participant_id)`.

## Visibility rules

- Only active members may post messages.
- The frame's `speaker_id` must equal the sender ID supplied to the registry.
- `members_only` messages are visible only to active members.
- `public` messages may be posted only in a public space and are visible to registered participants while the space remains public and open.
- Invitees do not receive message access before accepting an invitation.
- If a public space changes to private/invite-only, non-members lose access through the registry to its prior public messages. The messages are not erased.
- When a space closes, only current members can read its message history.

## Privacy and security

- A message stores a DialogueFrame, whose schema excludes raw source text, private reasoning, hidden prompts, internal state and private memory.
- Sender IDs remain caller-supplied claims, not authenticated identity.
- Visibility checks are local registry logic, not production network access control.
- Public visibility is an explicit per-message choice and requires the space itself to be public.
- No message is sent outside the process. No telemetry or provider is involved.

## Acceptance criteria

- Tests prove membership requirements, sender/frame consistency, default member-only visibility, explicit public visibility, invitee isolation, public-space visibility, visibility downgrade, closed-space history and event recording.
- Existing participant-space, dialogue and workbench tests remain green.
- Documentation accurately states local-only, in-memory and unauthenticated boundaries.

## Next slices

Build a local space browser for creating spaces and composing DialogueFrame messages. After that, design an opt-in transport adapter with explicit consent, recipient scope, retention and revocation before any network delivery.
