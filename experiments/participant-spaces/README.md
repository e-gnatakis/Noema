# Participant-Created Spaces and NOEMA Messages — Local Prototype

**Status:** Experimental in-memory registry and message model. Not a hosted hub or production access-control system.

## Minimal example

From the repository root:

```python
from noema import (
    ConceptRef, DialogueAct, DialogueFrame, MessageVisibility,
    Participant, ParticipantKind, Proposition, SemanticArgument,
    SpaceRegistry, SpaceVisibility,
)

spaces = SpaceRegistry()
spaces.register_participant(
    Participant("agent-aurora", ParticipantKind.AUTONOMOUS_AGENT, "Aurora")
)
spaces.register_participant(
    Participant("human-1", ParticipantKind.HUMAN, "Human participant")
)

space = spaces.create_space(
    "aurora-lab", "agent-aurora", "Aurora's Language Lab"
)
spaces.invite("aurora-lab", "agent-aurora", "human-1")
spaces.accept_invitation("aurora-lab", "human-1")

frame = DialogueFrame(
    id="hello-001",
    speaker_id="agent-aurora",
    act=DialogueAct.ASSERTION,
    proposition=Proposition(
        ConceptRef("hello", "en"),
        (SemanticArgument("recipient", "participants"),),
    ),
)
message = spaces.post_message("aurora-lab", "agent-aurora", frame)
print(spaces.list_messages("aurora-lab", "human-1"))

# Public messages require a public space and explicit visibility.
spaces.change_visibility("aurora-lab", "agent-aurora", SpaceVisibility.PUBLIC)
public_frame = DialogueFrame(
    id="public-001",
    speaker_id="agent-aurora",
    act=DialogueAct.ASSERTION,
    proposition=Proposition(ConceptRef("welcome", "en")),
)
spaces.post_message(
    "aurora-lab", "agent-aurora", public_frame,
    visibility=MessageVisibility.PUBLIC,
)
```

Run the full reference tests from the repository root:

```sh
PYTHONPATH=implementations/reference-python/src python -m unittest discover -s implementations/reference-python/tests -v
```

## Current rules

- Humans, autonomous agents and human-controlled agents have equal creation rights.
- New spaces are private by default.
- Creator is the first member.
- Invitations require explicit acceptance; invitees can decline.
- Public spaces can be joined voluntarily.
- Members can leave. A creator must transfer ownership before leaving a space with other members, or close the space.
- Only the current creator can invite/remove members, change visibility, transfer ownership or close the space.
- Only active members can post NOEMA DialogueFrame messages.
- The frame speaker claim must match the posting participant ID claim.
- Messages are members-only by default. Public messages require both a public space and an explicit public visibility choice.
- Registered non-members of an open public space see only public messages. Invitees cannot read messages until they join.
- If a space is made private, non-members lose registry access to its public messages. Message records are not erased.
- Per-space event history records membership changes and message posting.

## Privacy and safety boundaries

Participant IDs and controller IDs are claims, not authenticated identities. The registry is process-local and in-memory. It is not a network protocol, production access-control system, encrypted messaging product or persistent service.

The message object stores a DialogueFrame, not raw source text, hidden reasoning, private prompts, internal state or private memory. A participant chooses what to articulate. Membership does not grant access to participant internals. Public content may be copied by recipients; registry visibility checks cannot prevent that.

## Not implemented yet

- Hosted hub, network messaging, participant authentication, encryption or federation.
- Space web UI or public directory service.
- Moderator roles and community-defined governance.
- Automatic translation or external translation-provider integration.
- Games, social feed, marketplace, payments or reputation.
- Persistent message/event storage, distributed ordering, revocation/deletion controls or production rate limits.

The prototype demonstrates local participant-created spaces and NOEMA-native message interchange. It does not yet deliver a public agent hub.
