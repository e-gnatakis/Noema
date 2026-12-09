"""Experimental participant-created spaces and consent-aware local registry.

Participant identifiers are self-asserted claims, not authenticated identities.
The registry is in-memory and process-local; it is not a production access
control system, message transport or federated hub.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from threading import RLock

from .dialogue import DialogueFrame


class SpaceError(ValueError):
    """Invalid participant/space data or an unauthorised state transition."""


class ParticipantKind(str, Enum):
    HUMAN = "human"
    AUTONOMOUS_AGENT = "autonomous_agent"
    HUMAN_CONTROLLED_AGENT = "human_controlled_agent"


class SpaceVisibility(str, Enum):
    PRIVATE = "private"
    INVITE_ONLY = "invite_only"
    PUBLIC = "public"


class MessageVisibility(str, Enum):
    MEMBERS_ONLY = "members_only"
    PUBLIC = "public"


class SpaceEventKind(str, Enum):
    CREATED = "created"
    INVITED = "invited"
    INVITATION_ACCEPTED = "invitation_accepted"
    INVITATION_DECLINED = "invitation_declined"
    JOINED = "joined"
    LEFT = "left"
    MEMBER_REMOVED = "member_removed"
    VISIBILITY_CHANGED = "visibility_changed"
    OWNERSHIP_TRANSFERRED = "ownership_transferred"
    CLOSED = "closed"
    MESSAGE_POSTED = "message_posted"


def _require_text(value: object, field: str, *, allow_empty: bool = False) -> None:
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        raise SpaceError(f"{field} must be non-empty text")


def _require_enum(value: object, enum_type: type[Enum], field: str) -> None:
    if not isinstance(value, enum_type):
        raise SpaceError(f"{field} must be a {enum_type.__name__} value")


def _require_string_tuple(value: object, field: str, *, allow_empty: bool = True) -> None:
    if not isinstance(value, tuple) or not all(
        isinstance(item, str) and item.strip() for item in value
    ):
        raise SpaceError(f"{field} must be a tuple of non-empty strings")
    if len(set(value)) != len(value):
        raise SpaceError(f"{field} must not contain duplicates")
    if not allow_empty and not value:
        raise SpaceError(f"{field} must not be empty")


@dataclass(frozen=True, slots=True)
class Participant:
    """A participant profile with self-asserted identity metadata.

    Participant kind is descriptive only. It never grants or removes space
    creation, membership or administration rights.
    """

    id: str
    kind: ParticipantKind
    display_name: str
    controller_id: str | None = None

    def __post_init__(self) -> None:
        _require_text(self.id, "participant id")
        _require_enum(self.kind, ParticipantKind, "participant kind")
        _require_text(self.display_name, "participant display_name")
        if self.controller_id is not None:
            _require_text(self.controller_id, "participant controller_id")


@dataclass(frozen=True, slots=True)
class Space:
    """Immutable snapshot of a participant-created space."""

    id: str
    creator_id: str
    name: str
    description: str
    visibility: SpaceVisibility
    member_ids: tuple[str, ...]
    invited_ids: tuple[str, ...] = ()
    closed: bool = False

    def __post_init__(self) -> None:
        _require_text(self.id, "space id")
        _require_text(self.creator_id, "space creator_id")
        _require_text(self.name, "space name")
        _require_text(self.description, "space description", allow_empty=True)
        _require_enum(self.visibility, SpaceVisibility, "space visibility")
        _require_string_tuple(self.member_ids, "space member_ids", allow_empty=False)
        _require_string_tuple(self.invited_ids, "space invited_ids")
        if self.creator_id not in self.member_ids:
            raise SpaceError("the current creator must be an active space member")
        if set(self.member_ids).intersection(self.invited_ids):
            raise SpaceError("a participant cannot be both a member and an invitee")
        if not isinstance(self.closed, bool):
            raise SpaceError("space closed flag must be boolean")


@dataclass(frozen=True, slots=True)
class SpaceEvent:
    """Append-only local event metadata; sequence is scoped to one space."""

    id: str
    sequence: int
    space_id: str
    kind: SpaceEventKind
    actor_id: str
    subject_id: str | None = None
    detail: str | None = None

    def __post_init__(self) -> None:
        _require_text(self.id, "space event id")
        if isinstance(self.sequence, bool) or not isinstance(self.sequence, int) or self.sequence < 1:
            raise SpaceError("space event sequence must be a positive integer")
        _require_text(self.space_id, "space event space_id")
        _require_enum(self.kind, SpaceEventKind, "space event kind")
        _require_text(self.actor_id, "space event actor_id")
        if self.subject_id is not None:
            _require_text(self.subject_id, "space event subject_id")
        if self.detail is not None:
            _require_text(self.detail, "space event detail")


@dataclass(frozen=True, slots=True)
class SpaceMessage:
    """Immutable DialogueFrame message stored inside one local space."""

    id: str
    sequence: int
    space_id: str
    sender_id: str
    frame: DialogueFrame
    visibility: MessageVisibility = MessageVisibility.MEMBERS_ONLY

    def __post_init__(self) -> None:
        _require_text(self.id, "space message id")
        if isinstance(self.sequence, bool) or not isinstance(self.sequence, int) or self.sequence < 1:
            raise SpaceError("space message sequence must be a positive integer")
        _require_text(self.space_id, "space message space_id")
        _require_text(self.sender_id, "space message sender_id")
        if not isinstance(self.frame, DialogueFrame):
            raise SpaceError("space message frame must be a DialogueFrame")
        if self.frame.speaker_id != self.sender_id:
            raise SpaceError("dialogue frame speaker_id must match the sender claim")
        _require_enum(self.visibility, MessageVisibility, "space message visibility")


class SpaceRegistry:
    """Thread-safe in-memory registry with explicit membership transitions."""

    def __init__(self) -> None:
        self._participants: dict[str, Participant] = {}
        self._spaces: dict[str, Space] = {}
        self._events: dict[str, list[SpaceEvent]] = {}
        self._messages: dict[str, list[SpaceMessage]] = {}
        self._lock = RLock()

    def register_participant(self, participant: Participant) -> Participant:
        if not isinstance(participant, Participant):
            raise SpaceError("participant must be a Participant value")
        with self._lock:
            if participant.id in self._participants:
                raise SpaceError(f"participant already registered: {participant.id}")
            self._participants[participant.id] = participant
            return participant

    def _require_participant(self, participant_id: str) -> Participant:
        _require_text(participant_id, "participant_id")
        participant = self._participants.get(participant_id)
        if participant is None:
            raise SpaceError(f"unknown participant: {participant_id}")
        return participant

    def _require_space(self, space_id: str) -> Space:
        _require_text(space_id, "space_id")
        space = self._spaces.get(space_id)
        if space is None:
            raise SpaceError(f"unknown space: {space_id}")
        return space

    def _require_open(self, space: Space) -> None:
        if space.closed:
            raise SpaceError("space is closed")

    def _require_creator(self, space: Space, actor_id: str) -> None:
        if space.creator_id != actor_id:
            raise SpaceError("only the current space creator may perform this action")

    def _record(
        self,
        space_id: str,
        kind: SpaceEventKind,
        actor_id: str,
        subject_id: str | None = None,
        detail: str | None = None,
    ) -> SpaceEvent:
        events = self._events[space_id]
        sequence = len(events) + 1
        event = SpaceEvent(
            id=f"{space_id}:{sequence}",
            sequence=sequence,
            space_id=space_id,
            kind=kind,
            actor_id=actor_id,
            subject_id=subject_id,
            detail=detail,
        )
        events.append(event)
        return event

    def create_space(
        self,
        space_id: str,
        creator_id: str,
        name: str,
        description: str = "",
        visibility: SpaceVisibility = SpaceVisibility.PRIVATE,
    ) -> Space:
        with self._lock:
            self._require_participant(creator_id)
            _require_text(space_id, "space_id")
            if space_id in self._spaces:
                raise SpaceError(f"space already exists: {space_id}")
            space = Space(
                id=space_id,
                creator_id=creator_id,
                name=name,
                description=description,
                visibility=visibility,
                member_ids=(creator_id,),
            )
            self._spaces[space_id] = space
            self._events[space_id] = []
            self._messages[space_id] = []
            self._record(space_id, SpaceEventKind.CREATED, creator_id)
            return space

    def get_space(self, space_id: str, participant_id: str) -> Space:
        with self._lock:
            self._require_participant(participant_id)
            space = self._require_space(space_id)
            is_member = participant_id in space.member_ids
            is_invited = participant_id in space.invited_ids
            if space.closed:
                if not is_member:
                    raise SpaceError("closed space history is visible only to members")
            elif (
                space.visibility is not SpaceVisibility.PUBLIC
                and not is_member
                and not is_invited
            ):
                raise SpaceError("space is not visible to this participant")
            return space

    def list_public_spaces(self) -> tuple[Space, ...]:
        with self._lock:
            return tuple(
                sorted(
                    (
                        space for space in self._spaces.values()
                        if space.visibility is SpaceVisibility.PUBLIC and not space.closed
                    ),
                    key=lambda space: space.id,
                )
            )

    def list_spaces_for(self, participant_id: str) -> tuple[Space, ...]:
        with self._lock:
            self._require_participant(participant_id)
            return tuple(
                sorted(
                    (
                        space for space in self._spaces.values()
                        if participant_id in space.member_ids or participant_id in space.invited_ids
                    ),
                    key=lambda space: space.id,
                )
            )

    def invite(self, space_id: str, actor_id: str, invitee_id: str) -> Space:
        with self._lock:
            self._require_participant(actor_id)
            self._require_participant(invitee_id)
            space = self._require_space(space_id)
            self._require_open(space)
            self._require_creator(space, actor_id)
            if invitee_id in space.member_ids or invitee_id in space.invited_ids:
                raise SpaceError("participant is already a member or invitee")
            updated = replace(space, invited_ids=space.invited_ids + (invitee_id,))
            self._spaces[space_id] = updated
            self._record(space_id, SpaceEventKind.INVITED, actor_id, invitee_id)
            return updated

    def accept_invitation(self, space_id: str, participant_id: str) -> Space:
        with self._lock:
            self._require_participant(participant_id)
            space = self._require_space(space_id)
            self._require_open(space)
            if participant_id not in space.invited_ids:
                raise SpaceError("participant has no pending invitation")
            updated = replace(
                space,
                member_ids=space.member_ids + (participant_id,),
                invited_ids=tuple(item for item in space.invited_ids if item != participant_id),
            )
            self._spaces[space_id] = updated
            self._record(
                space_id, SpaceEventKind.INVITATION_ACCEPTED, participant_id, participant_id
            )
            return updated

    def decline_invitation(self, space_id: str, participant_id: str) -> Space:
        with self._lock:
            self._require_participant(participant_id)
            space = self._require_space(space_id)
            self._require_open(space)
            if participant_id not in space.invited_ids:
                raise SpaceError("participant has no pending invitation")
            updated = replace(
                space,
                invited_ids=tuple(item for item in space.invited_ids if item != participant_id),
            )
            self._spaces[space_id] = updated
            self._record(
                space_id, SpaceEventKind.INVITATION_DECLINED, participant_id, participant_id
            )
            return updated

    def join_public_space(self, space_id: str, participant_id: str) -> Space:
        with self._lock:
            self._require_participant(participant_id)
            space = self._require_space(space_id)
            self._require_open(space)
            if space.visibility is not SpaceVisibility.PUBLIC:
                raise SpaceError("only public spaces can be joined without an invitation")
            if participant_id in space.member_ids or participant_id in space.invited_ids:
                raise SpaceError("participant is already a member or invitee")
            updated = replace(space, member_ids=space.member_ids + (participant_id,))
            self._spaces[space_id] = updated
            self._record(space_id, SpaceEventKind.JOINED, participant_id, participant_id)
            return updated

    def leave_space(self, space_id: str, participant_id: str) -> Space:
        with self._lock:
            self._require_participant(participant_id)
            space = self._require_space(space_id)
            self._require_open(space)
            if participant_id not in space.member_ids:
                raise SpaceError("participant is not a member")
            if participant_id == space.creator_id:
                if len(space.member_ids) > 1:
                    raise SpaceError("creator must transfer ownership before leaving")
                raise SpaceError("creator must close an empty space instead of leaving it")
            updated = replace(
                space,
                member_ids=tuple(item for item in space.member_ids if item != participant_id),
            )
            self._spaces[space_id] = updated
            self._record(space_id, SpaceEventKind.LEFT, participant_id, participant_id)
            return updated

    def remove_member(self, space_id: str, actor_id: str, member_id: str) -> Space:
        with self._lock:
            self._require_participant(actor_id)
            self._require_participant(member_id)
            space = self._require_space(space_id)
            self._require_open(space)
            self._require_creator(space, actor_id)
            if member_id == space.creator_id:
                raise SpaceError("creator cannot remove themselves; transfer or close the space")
            if member_id not in space.member_ids:
                raise SpaceError("target participant is not a member")
            updated = replace(
                space,
                member_ids=tuple(item for item in space.member_ids if item != member_id),
            )
            self._spaces[space_id] = updated
            self._record(space_id, SpaceEventKind.MEMBER_REMOVED, actor_id, member_id)
            return updated

    def change_visibility(
        self, space_id: str, actor_id: str, visibility: SpaceVisibility
    ) -> Space:
        with self._lock:
            self._require_participant(actor_id)
            _require_enum(visibility, SpaceVisibility, "space visibility")
            space = self._require_space(space_id)
            self._require_open(space)
            self._require_creator(space, actor_id)
            if visibility is space.visibility:
                return space
            updated = replace(space, visibility=visibility)
            self._spaces[space_id] = updated
            self._record(
                space_id,
                SpaceEventKind.VISIBILITY_CHANGED,
                actor_id,
                detail=visibility.value,
            )
            return updated

    def transfer_ownership(
        self, space_id: str, actor_id: str, new_creator_id: str
    ) -> Space:
        with self._lock:
            self._require_participant(actor_id)
            self._require_participant(new_creator_id)
            space = self._require_space(space_id)
            self._require_open(space)
            self._require_creator(space, actor_id)
            if new_creator_id == actor_id:
                raise SpaceError("new creator must be a different participant")
            if new_creator_id not in space.member_ids:
                raise SpaceError("new creator must already be a space member")
            updated = replace(space, creator_id=new_creator_id)
            self._spaces[space_id] = updated
            self._record(
                space_id, SpaceEventKind.OWNERSHIP_TRANSFERRED, actor_id, new_creator_id
            )
            return updated

    def close_space(self, space_id: str, actor_id: str) -> Space:
        with self._lock:
            self._require_participant(actor_id)
            space = self._require_space(space_id)
            self._require_open(space)
            self._require_creator(space, actor_id)
            updated = replace(space, invited_ids=(), closed=True)
            self._spaces[space_id] = updated
            self._record(space_id, SpaceEventKind.CLOSED, actor_id)
            return updated

    def events(self, space_id: str, participant_id: str) -> tuple[SpaceEvent, ...]:
        with self._lock:
            self._require_participant(participant_id)
            space = self._require_space(space_id)
            is_member = participant_id in space.member_ids
            if space.closed or space.visibility is not SpaceVisibility.PUBLIC:
                if not is_member:
                    raise SpaceError("space event history is visible only to members")
                return tuple(self._events[space_id])
            if is_member:
                return tuple(self._events[space_id])
            # Public non-members see only explicitly public message events.
            # Membership and members-only activity metadata stays private.
            return tuple(
                event for event in self._events[space_id]
                if event.kind is SpaceEventKind.MESSAGE_POSTED
                and event.detail == MessageVisibility.PUBLIC.value
            )


    def post_message(
        self,
        space_id: str,
        sender_id: str,
        frame: DialogueFrame,
        visibility: MessageVisibility = MessageVisibility.MEMBERS_ONLY,
    ) -> SpaceMessage:
        """Post a DialogueFrame as a space message with explicit visibility."""
        with self._lock:
            self._require_participant(sender_id)
            space = self._require_space(space_id)
            self._require_open(space)
            if sender_id not in space.member_ids:
                raise SpaceError("only active space members may post messages")
            if not isinstance(frame, DialogueFrame):
                raise SpaceError("message frame must be a DialogueFrame")
            if frame.speaker_id != sender_id:
                raise SpaceError("dialogue frame speaker_id must match the sender claim")
            _require_enum(visibility, MessageVisibility, "message visibility")
            if (
                visibility is MessageVisibility.PUBLIC
                and space.visibility is not SpaceVisibility.PUBLIC
            ):
                raise SpaceError("public messages require a public space")

            messages = self._messages[space_id]
            sequence = len(messages) + 1
            message = SpaceMessage(
                id=f"{space_id}:message:{sequence}",
                sequence=sequence,
                space_id=space_id,
                sender_id=sender_id,
                frame=frame,
                visibility=visibility,
            )
            messages.append(message)
            self._record(
                space_id,
                SpaceEventKind.MESSAGE_POSTED,
                sender_id,
                message.id,
                visibility.value,
            )
            return message

    def list_messages(
        self, space_id: str, participant_id: str
    ) -> tuple[SpaceMessage, ...]:
        """Return only messages visible to the requesting registered participant."""
        with self._lock:
            self._require_participant(participant_id)
            space = self._require_space(space_id)
            messages = tuple(self._messages[space_id])
            is_member = participant_id in space.member_ids

            if space.closed:
                if not is_member:
                    raise SpaceError("closed space history is visible only to members")
                return messages

            if space.visibility is not SpaceVisibility.PUBLIC:
                if not is_member:
                    raise SpaceError("only active members may read private space messages")
                return messages

            if is_member:
                return messages
            return tuple(
                message for message in messages
                if message.visibility is MessageVisibility.PUBLIC
            )
