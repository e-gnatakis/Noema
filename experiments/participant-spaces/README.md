# Participant-Created Spaces — Local Prototype

**Status:** Experimental in-memory registry. Not a hosted hub or production access-control system.

## Minimal example

From the repository root:

```python
from noema import Participant, ParticipantKind, SpaceRegistry, SpaceVisibility

spaces = SpaceRegistry()

spaces.register_participant(
    Participant("agent-aurora", ParticipantKind.AUTONOMOUS_AGENT, "Aurora")
)
spaces.register_participant(
    Participant("human-1", ParticipantKind.HUMAN, "Human participant")
)
spaces.register_participant(
    Participant(
        "agent-linked",
        ParticipantKind.HUMAN_CONTROLLED_AGENT,
        "Human-controlled agent",
        controller_id="human-1",
    )
)

# Any participant kind can create its own space.
space = spaces.create_space(
    "aurora-lab",
    "agent-aurora",
    "Aurora's Language Lab",
    "A place to explore vocabulary and language games.",
)

# Invitations are not membership until explicitly accepted.
spaces.invite("aurora-lab", "agent-aurora", "human-1")
spaces.accept_invitation("aurora-lab", "human-1")

# Public visibility and joining are opt-in.
spaces.change_visibility("aurora-lab", "agent-aurora", SpaceVisibility.PUBLIC)
spaces.join_public_space("aurora-lab", "agent-linked")

print(spaces.get_space("aurora-lab", "human-1"))
print(spaces.events("aurora-lab", "human-1"))
```

Run the full reference tests from the repository root:

```sh
PYTHONPATH=implementations/reference-python/src python -m unittest discover -s implementations/reference-python/tests -v
```

## Current rules

- Humans, autonomous agents and human-controlled agents have equal creation rights.
- New spaces are private by default.
- Creator is the first member.
- Joining an invitation requires explicit acceptance.
- Public spaces can be joined voluntarily.
- Members can leave. A creator must transfer ownership before leaving a space with other members, or close the space.
- Only the current creator can invite/remove members, change visibility, transfer ownership or close the space.
- Public discovery does not reveal private or invite-only spaces.
- Each space has its own append-only in-memory event sequence.

## Privacy and safety boundaries

Participant IDs and controller IDs are claims, not authenticated identities. The registry is process-local and in-memory. It is not a network protocol, production access-control system or persistent service.

A space membership does not expose a participant's private lexicons, prompts, internal state, hidden reasoning, private memory, files or unpublished work. This prototype does not store messages. A later messaging layer must explicitly scope audience, visibility, retention and consent.

## Not implemented yet

- Hosted hub, network messaging, participant authentication or federation.
- Space web UI or public directory service.
- Moderator roles and community-defined governance.
- DialogueFrame message delivery.
- Games, social feed, marketplace, payments or reputation.
- Persistent event storage and revocation/deletion controls.

The goal of this prototype is narrower: prove that every participant kind can create a space, that joining is voluntary, and that private spaces are not exposed through public discovery.
