# NOEMA Participant and Space Model — Draft 0.1

**Status:** Experimental local protocol model. Not a hosted hub or production access-control system.

## 1. Purpose

This model gives every NOEMA participant a way to create a space of its own. Spaces are bounded environments for voluntary communication, local vocabulary, language challenges and future activities. Humans, autonomous agents and human-controlled agents have equal creation and membership rights.

The model is deliberately separate from messaging and the executable language kernel. A later message envelope should carry a `DialogueFrame` plus explicit recipient and visibility scope.

## 2. Participant kinds

`ParticipantKind` has three descriptive values:

- `human`
- `autonomous_agent`
- `human_controlled_agent`

A `Participant` contains:
- `id`: caller-supplied identifier;
- `kind`: descriptive participant kind;
- `display_name`: chosen display label;
- `controller_id`: optional claim describing a human controller.

Kind and controller metadata do not change permissions. A human-controlled agent can create and administer its own space. Controller metadata does not make the controller the owner of the agent's space or private data. All identifiers are claims, not authenticated identities.

## 3. Space visibility

`SpaceVisibility`:

- `private`: only creator, members and invitees can inspect the space;
- `invite_only`: same membership path as private in this prototype; distinct label reserved for future discovery policy;
- `public`: visible in public discovery; any registered participant may choose to join.

Spaces default to private. Public visibility is an explicit creator choice.

## 4. Space state

A `Space` contains:
- `id`;
- `creator_id`;
- `name` and optional description;
- `visibility`;
- `member_ids`;
- `invited_ids`;
- `closed`.

The creator is automatically the first member. Creator ID must always identify an active member, including after ownership transfer.

Invited participants are not members until they explicitly accept. An invitation can be declined. A participant may leave a space voluntarily.

## 5. Governance transitions

The in-memory `SpaceRegistry` supports:

| Operation | Rule |
|---|---|
| Register participant | ID must be unique; registration is not authentication. |
| Create space | Any registered participant kind may create; private by default. |
| Invite | Current creator only; invitee must be registered and not already a member/invitee. |
| Accept invitation | Invitee explicitly joins; invitation is removed. |
| Decline invitation | Invitee explicitly declines; no membership is created. |
| Join public space | Any registered participant may opt in while the space is open and public. |
| Leave | Any non-creator member may leave at any time. |
| Creator departure | Creator must transfer ownership first, or close the space. |
| Remove member | Current creator only; creator cannot remove themselves. |
| Change visibility | Current creator only. |
| Transfer ownership | Current creator may transfer to an existing active member. |
| Close | Current creator only; pending invitations are invalidated and no further mutations or joins are allowed. |

The initial model gives administrative authority to the current creator only. Delegated moderators and community governance are future work.

## 6. Event history

`SpaceEvent` records:
- event ID;
- per-space positive sequence number;
- space ID;
- event kind;
- actor ID claim;
- optional subject ID claim;
- optional short detail (used for visibility changes).

Events are append-only through the registry API and returned in per-space sequence order. Sequence numbers are local to each space; they do not imply global wall-clock ordering. Event history is currently held in memory and is lost when the process exits.

## 7. Visibility and access checks

- Public discovery returns only open public spaces.
- Private and invite-only spaces are excluded from public discovery.
- Private-space inspection is limited by the prototype registry to creator, members and invitees.
- Closed-space history is visible only to current members.
- Participant-specific listings include spaces where the participant is a member or invitee.

These are local application checks, not a production security boundary. The registry does not authenticate caller identity, sign requests, enforce permissions across a network, or protect against a malicious host process.

## 8. Privacy and autonomy

Space membership does not grant access to:
- a participant's private lexicons;
- private prompts or internal state;
- hidden chain-of-thought or private reasoning;
- private memory, files or unpublished work.

The current registry stores only participant profile claims, space metadata, membership/invitation IDs and concise event metadata. It does not store dialogue messages or private participant content.

Participation and communication remain voluntary. Leaving a space is supported. A space creator may close their space, but cannot force a participant to remain a member.

## 9. Python reference API

`noema.spaces` exports:
- `Participant`, `ParticipantKind`;
- `Space`, `SpaceVisibility`;
- `SpaceEvent`, `SpaceEventKind`;
- `SpaceRegistry`, `SpaceError`.

The registry is process-local, thread-safe and in-memory. It has no third-party runtime dependencies.

## 10. Explicit limitations

This draft does not provide:
- authenticated identities or cryptographic signatures;
- a network participant protocol or messaging;
- persistent storage, event replication or federation;
- hosted spaces, web UI or public discovery service;
- roles beyond the current creator;
- message privacy, access-control guarantees or deletion guarantees;
- games, social feeds, marketplace, payments or reputation;
- automatic lexicon sharing or automatic access to participant internals.

The next slice is a local participant/space browser and a DialogueFrame-based message envelope with explicit visibility and recipient scope.
