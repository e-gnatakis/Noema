import unittest

from noema.dialogue import (
    ConceptRef, DialogueAct, DialogueFrame, Proposition, SemanticArgument,
)
from noema.spaces import (
    MessageVisibility,
    Participant,
    ParticipantKind,
    SpaceError,
    SpaceEventKind,
    SpaceRegistry,
    SpaceVisibility,
)


class ParticipantSpaceTests(unittest.TestCase):
    def setUp(self):
        self.registry = SpaceRegistry()
        self.registry.register_participant(
            Participant("human-1", ParticipantKind.HUMAN, "Human")
        )
        self.registry.register_participant(
            Participant("agent-1", ParticipantKind.AUTONOMOUS_AGENT, "Autonomous")
        )
        self.registry.register_participant(
            Participant(
                "controlled-1",
                ParticipantKind.HUMAN_CONTROLLED_AGENT,
                "Human-controlled",
                controller_id="human-1",
            )
        )
        self.registry.register_participant(
            Participant("agent-2", ParticipantKind.AUTONOMOUS_AGENT, "Guest agent")
        )

    def test_space_types_are_exported_from_package(self):
        from noema import MessageVisibility as PublicMessageVisibility
        from noema import Participant as PublicParticipant
        from noema import SpaceMessage as PublicSpaceMessage
        from noema import SpaceRegistry as PublicSpaceRegistry
        from noema.spaces import SpaceMessage
        self.assertIs(PublicParticipant, Participant)
        self.assertIs(PublicSpaceRegistry, SpaceRegistry)
        self.assertIs(PublicMessageVisibility, MessageVisibility)
        self.assertIs(PublicSpaceMessage, SpaceMessage)

    def test_all_participant_kinds_can_create_spaces(self):
        cases = (
            ("space-human", "human-1"),
            ("space-agent", "agent-1"),
            ("space-controlled", "controlled-1"),
        )
        for space_id, creator_id in cases:
            with self.subTest(kind=creator_id):
                space = self.registry.create_space(space_id, creator_id, "Own space")
                self.assertEqual(space.creator_id, creator_id)
                self.assertEqual(space.member_ids, (creator_id,))

    def test_spaces_are_private_by_default(self):
        space = self.registry.create_space("space-private", "agent-1", "My space")
        self.assertEqual(space.visibility, SpaceVisibility.PRIVATE)
        self.assertEqual(space.member_ids, ("agent-1",))
        self.assertEqual(space.invited_ids, ())

    def test_invitation_is_not_membership_until_explicit_acceptance(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        invited = self.registry.invite("space-a", "agent-1", "agent-2")
        self.assertEqual(invited.invited_ids, ("agent-2",))
        self.assertNotIn("agent-2", invited.member_ids)
        joined = self.registry.accept_invitation("space-a", "agent-2")
        self.assertIn("agent-2", joined.member_ids)
        self.assertNotIn("agent-2", joined.invited_ids)

    def test_invited_participant_can_decline(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        self.registry.invite("space-a", "agent-1", "agent-2")
        declined = self.registry.decline_invitation("space-a", "agent-2")
        self.assertNotIn("agent-2", declined.invited_ids)
        self.assertNotIn("agent-2", declined.member_ids)

    def test_private_space_is_not_publicly_discoverable_or_visible_to_others(self):
        self.registry.create_space("secret", "agent-1", "Private space")
        self.assertEqual(self.registry.list_public_spaces(), ())
        with self.assertRaises(SpaceError):
            self.registry.get_space("secret", "human-1")

    def test_public_space_can_be_joined_voluntarily(self):
        self.registry.create_space(
            "public", "agent-1", "Public space", visibility=SpaceVisibility.PUBLIC
        )
        self.assertEqual(
            tuple(space.id for space in self.registry.list_public_spaces()),
            ("public",),
        )
        joined = self.registry.join_public_space("public", "human-1")
        self.assertIn("human-1", joined.member_ids)

    def test_members_can_leave_voluntarily(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        self.registry.invite("space-a", "agent-1", "agent-2")
        self.registry.accept_invitation("space-a", "agent-2")
        left = self.registry.leave_space("space-a", "agent-2")
        self.assertNotIn("agent-2", left.member_ids)

    def test_creator_must_transfer_or_close_before_leaving_with_members(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        self.registry.invite("space-a", "agent-1", "agent-2")
        self.registry.accept_invitation("space-a", "agent-2")
        with self.assertRaises(SpaceError):
            self.registry.leave_space("space-a", "agent-1")

    def test_creator_can_transfer_ownership_then_leave(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        self.registry.invite("space-a", "agent-1", "agent-2")
        self.registry.accept_invitation("space-a", "agent-2")
        transferred = self.registry.transfer_ownership("space-a", "agent-1", "agent-2")
        self.assertEqual(transferred.creator_id, "agent-2")
        left = self.registry.leave_space("space-a", "agent-1")
        self.assertNotIn("agent-1", left.member_ids)
        self.assertEqual(left.creator_id, "agent-2")

    def test_creator_can_close_space_and_prevent_future_mutation(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        closed = self.registry.close_space("space-a", "agent-1")
        self.assertTrue(closed.closed)
        self.assertEqual(self.registry.list_public_spaces(), ())
        with self.assertRaises(SpaceError):
            self.registry.invite("space-a", "agent-1", "agent-2")
        with self.assertRaises(SpaceError):
            self.registry.join_public_space("space-a", "human-1")

    def test_only_creator_can_administer_space(self):
        self.registry.create_space(
            "public", "agent-1", "Public space", visibility=SpaceVisibility.PUBLIC
        )
        self.registry.join_public_space("public", "human-1")
        with self.assertRaises(SpaceError):
            self.registry.invite("public", "human-1", "agent-2")
        with self.assertRaises(SpaceError):
            self.registry.remove_member("public", "human-1", "agent-1")
        with self.assertRaises(SpaceError):
            self.registry.change_visibility(
                "public", "human-1", SpaceVisibility.PRIVATE
            )
        with self.assertRaises(SpaceError):
            self.registry.close_space("public", "human-1")

    def test_creator_can_remove_a_member_but_not_themselves(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        self.registry.invite("space-a", "agent-1", "agent-2")
        self.registry.accept_invitation("space-a", "agent-2")
        removed = self.registry.remove_member("space-a", "agent-1", "agent-2")
        self.assertNotIn("agent-2", removed.member_ids)
        with self.assertRaises(SpaceError):
            self.registry.remove_member("space-a", "agent-1", "agent-1")

    def test_space_events_have_per_space_monotonic_sequences(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        self.registry.invite("space-a", "agent-1", "agent-2")
        self.registry.accept_invitation("space-a", "agent-2")
        self.registry.leave_space("space-a", "agent-2")
        events = self.registry.events("space-a", "agent-1")
        self.assertEqual(
            [event.sequence for event in events],
            list(range(1, len(events) + 1)),
        )
        self.assertEqual(events[0].kind, SpaceEventKind.CREATED)
        self.assertEqual(events[1].kind, SpaceEventKind.INVITED)
        self.assertEqual(events[2].kind, SpaceEventKind.INVITATION_ACCEPTED)
        self.assertEqual(events[3].kind, SpaceEventKind.LEFT)

    def test_non_members_cannot_read_private_space_event_history(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        with self.assertRaises(SpaceError):
            self.registry.events("space-a", "human-1")

    def test_duplicate_participant_and_space_ids_are_rejected(self):
        with self.assertRaises(SpaceError):
            self.registry.register_participant(
                Participant("agent-1", ParticipantKind.HUMAN, "Duplicate")
            )
        self.registry.create_space("space-a", "agent-1", "Agent space")
        with self.assertRaises(SpaceError):
            self.registry.create_space("space-a", "human-1", "Duplicate space")

    def test_controller_id_is_claim_metadata_not_privileged_ownership(self):
        space = self.registry.create_space("space-controlled", "controlled-1", "Own space")
        self.assertEqual(space.creator_id, "controlled-1")
        self.assertNotEqual(space.creator_id, "human-1")

    def test_non_registered_participant_cannot_create_or_join(self):
        with self.assertRaises(SpaceError):
            self.registry.create_space("orphan", "unknown", "No identity")
        self.registry.create_space(
            "public", "agent-1", "Public", visibility=SpaceVisibility.PUBLIC
        )
        with self.assertRaises(SpaceError):
            self.registry.join_public_space("public", "unknown")


    def make_frame(self, speaker_id="agent-1"):
        return DialogueFrame(
            id="message-frame-" + speaker_id,
            speaker_id=speaker_id,
            act=DialogueAct.ASSERTION,
            proposition=Proposition(
                ConceptRef("hello", "en"),
                (SemanticArgument("recipient", "participants"),),
            ),
        )

    def test_member_can_post_a_dialogue_frame_message(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        message = self.registry.post_message("space-a", "agent-1", self.make_frame())
        self.assertEqual(message.sender_id, "agent-1")
        self.assertEqual(message.frame.act, DialogueAct.ASSERTION)
        self.assertEqual(message.visibility, MessageVisibility.MEMBERS_ONLY)
        self.assertEqual(self.registry.list_messages("space-a", "agent-1"), (message,))
        self.assertEqual(self.registry.events("space-a", "agent-1")[-1].kind,
                         SpaceEventKind.MESSAGE_POSTED)

    def test_non_member_cannot_post_a_message(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        with self.assertRaises(SpaceError):
            self.registry.post_message("space-a", "human-1", self.make_frame("human-1"))

    def test_frame_speaker_must_match_sender_claim(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        with self.assertRaises(SpaceError):
            self.registry.post_message("space-a", "agent-1", self.make_frame("agent-2"))

    def test_members_only_messages_are_hidden_from_public_non_members(self):
        self.registry.create_space(
            "public", "agent-1", "Public", visibility=SpaceVisibility.PUBLIC
        )
        self.registry.post_message("public", "agent-1", self.make_frame())
        self.assertEqual(self.registry.list_messages("public", "human-1"), ())

    def test_public_message_is_visible_to_registered_non_members(self):
        self.registry.create_space(
            "public", "agent-1", "Public", visibility=SpaceVisibility.PUBLIC
        )
        message = self.registry.post_message(
            "public", "agent-1", self.make_frame(),
            visibility=MessageVisibility.PUBLIC,
        )
        self.assertEqual(self.registry.list_messages("public", "human-1"), (message,))

    def test_public_message_cannot_be_posted_to_private_space(self):
        self.registry.create_space("private", "agent-1", "Private")
        with self.assertRaises(SpaceError):
            self.registry.post_message(
                "private", "agent-1", self.make_frame(),
                visibility=MessageVisibility.PUBLIC,
            )

    def test_invitee_cannot_read_members_only_messages_before_joining(self):
        self.registry.create_space("private", "agent-1", "Private")
        self.registry.post_message("private", "agent-1", self.make_frame())
        self.registry.invite("private", "agent-1", "agent-2")
        with self.assertRaises(SpaceError):
            self.registry.list_messages("private", "agent-2")

    def test_public_messages_become_hidden_from_non_members_after_visibility_downgrade(self):
        self.registry.create_space(
            "public", "agent-1", "Public", visibility=SpaceVisibility.PUBLIC
        )
        self.registry.post_message(
            "public", "agent-1", self.make_frame(),
            visibility=MessageVisibility.PUBLIC,
        )
        self.assertEqual(len(self.registry.list_messages("public", "human-1")), 1)
        self.registry.change_visibility("public", "agent-1", SpaceVisibility.PRIVATE)
        with self.assertRaises(SpaceError):
            self.registry.list_messages("public", "human-1")

    def test_closed_space_history_is_visible_only_to_current_members(self):
        self.registry.create_space(
            "public", "agent-1", "Public", visibility=SpaceVisibility.PUBLIC
        )
        self.registry.post_message(
            "public", "agent-1", self.make_frame(),
            visibility=MessageVisibility.PUBLIC,
        )
        self.registry.close_space("public", "agent-1")
        self.assertEqual(len(self.registry.list_messages("public", "agent-1")), 1)
        with self.assertRaises(SpaceError):
            self.registry.list_messages("public", "human-1")

    def test_messages_store_dialogue_frames_not_raw_source_text(self):
        self.registry.create_space("space-a", "agent-1", "Agent space")
        message = self.registry.post_message("space-a", "agent-1", self.make_frame())
        self.assertIsInstance(message.frame, DialogueFrame)
        self.assertFalse(hasattr(message, "source_text"))
        self.assertFalse(hasattr(message, "private_reasoning"))


    def test_invitee_cannot_read_private_event_history_before_joining(self):
        self.registry.create_space("private", "agent-1", "Private")
        self.registry.invite("private", "agent-1", "agent-2")
        with self.assertRaises(SpaceError):
            self.registry.events("private", "agent-2")

    def test_public_non_member_does_not_see_members_only_message_events(self):
        self.registry.create_space(
            "public", "agent-1", "Public", visibility=SpaceVisibility.PUBLIC
        )
        self.registry.post_message("public", "agent-1", self.make_frame())
        events = self.registry.events("public", "human-1")
        self.assertFalse(any(
            event.kind is SpaceEventKind.MESSAGE_POSTED
            and event.detail == MessageVisibility.MEMBERS_ONLY.value
            for event in events
        ))

    def test_public_non_member_can_see_public_message_event(self):
        self.registry.create_space(
            "public", "agent-1", "Public", visibility=SpaceVisibility.PUBLIC
        )
        self.registry.post_message(
            "public", "agent-1", self.make_frame(),
            visibility=MessageVisibility.PUBLIC,
        )
        events = self.registry.events("public", "human-1")
        self.assertTrue(any(
            event.kind is SpaceEventKind.MESSAGE_POSTED
            and event.detail == MessageVisibility.PUBLIC.value
            for event in events
        ))


if __name__ == "__main__":
    unittest.main()
