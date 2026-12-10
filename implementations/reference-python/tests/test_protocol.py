import unittest
from dataclasses import FrozenInstanceError

from noema.dialogue import DialogueAct, DialogueFrame, Proposition, ConceptRef
from noema.protocol import (
    DeliveryReceipt,
    DestinationKind,
    IdentityAssessment,
    IdentityEvidenceState,
    ParticipantReference,
    ProtocolDestination,
    ProtocolEnvelope,
    ProtocolError,
    ProtocolExtension,
    ReceiptKind,
)


def make_frame(speaker_id="agent-a"):
    return DialogueFrame(
        id="frame-1",
        speaker_id=speaker_id,
        act=DialogueAct.ASSERTION,
        proposition=Proposition(ConceptRef("hello", "en")),
    )


def make_envelope(**overrides):
    values = {
        "message_id": "instance-a:message:1",
        "sender": ParticipantReference("agent-a", "instance-a", kind="autonomous_agent"),
        "destination": ProtocolDestination(DestinationKind.SPACE, "space-1", "instance-a"),
        "frame": make_frame(),
        "created_at": "2026-12-10T10:00:00Z",
        "expires_at": "2026-12-10T11:00:00+00:00",
        "causal_parents": ("instance-a:message:0",),
        "extensions": (
            ProtocolExtension("org.noema.example", "1", '{"flag":true}'),
        ),
    }
    values.update(overrides)
    return ProtocolEnvelope(**values)


class ParticipantProtocolTests(unittest.TestCase):
    def test_envelope_serializes_deterministically_and_preserves_unicode(self):
        envelope = make_envelope(frame=DialogueFrame(
            id="frame-2",
            speaker_id="agent-a",
            act=DialogueAct.ASSERTION,
            proposition=Proposition(ConceptRef("νόημα", "el")),
        ))
        self.assertEqual(envelope.to_json(), envelope.to_json())
        self.assertIn("νόημα", envelope.to_json())

    def test_envelope_round_trip_shape_contains_separate_protocol_and_frame_versions(self):
        data = make_envelope().to_dict()
        self.assertEqual(data["protocol_version"], "0.1")
        self.assertEqual(data["frame"]["schema_version"], "0.1")
        self.assertEqual(data["destination"]["kind"], "space")

    def test_sender_must_match_frame_speaker_claim(self):
        with self.assertRaises(ProtocolError):
            make_envelope(frame=make_frame("different-agent"))

    def test_participant_reference_is_a_claim_not_authentication(self):
        reference = ParticipantReference("agent-a", "instance-a")
        self.assertEqual(reference.participant_id, "agent-a")
        assessment = IdentityAssessment(IdentityEvidenceState.CLAIMED)
        self.assertIsNone(assessment.assessed_by)
        self.assertIsNone(assessment.method)

    def test_non_claimed_identity_assessment_requires_assessor_and_method(self):
        with self.assertRaises(ProtocolError):
            IdentityAssessment(IdentityEvidenceState.CRYPTOGRAPHICALLY_AUTHENTICATED)
        assessment = IdentityAssessment(
            IdentityEvidenceState.CRYPTOGRAPHICALLY_AUTHENTICATED,
            assessed_by="instance-a",
            method="documented-profile-name",
        )
        self.assertEqual(assessment.state, IdentityEvidenceState.CRYPTOGRAPHICALLY_AUTHENTICATED)

    def test_claimed_identity_cannot_masquerade_as_verified_assessment(self):
        with self.assertRaises(ProtocolError):
            IdentityAssessment(
                IdentityEvidenceState.CLAIMED,
                assessed_by="instance-a",
                method="trust-me",
            )

    def test_kind_is_descriptive_metadata_not_an_authorization_field(self):
        human = ParticipantReference("human-a", "instance-a", kind="human")
        autonomous = ParticipantReference("agent-a", "instance-a", kind="autonomous_agent")
        controlled = ParticipantReference(
            "agent-b", "instance-a", kind="human_controlled_agent"
        )
        self.assertEqual(
            {human.kind, autonomous.kind, controlled.kind},
            {"human", "autonomous_agent", "human_controlled_agent"},
        )
        for reference in (human, autonomous, controlled):
            self.assertNotIn("permissions", reference.to_dict())

    def test_timezone_is_required_for_timestamps(self):
        with self.assertRaises(ProtocolError):
            make_envelope(created_at="2026-12-10T10:00:00")

    def test_expiry_must_follow_creation(self):
        with self.assertRaises(ProtocolError):
            make_envelope(
                created_at="2026-12-10T11:00:00Z",
                expires_at="2026-12-10T10:00:00Z",
            )

    def test_duplicate_causal_parents_are_rejected(self):
        with self.assertRaises(ProtocolError):
            make_envelope(causal_parents=("message-a", "message-a"))

    def test_duplicate_extension_namespace_version_is_rejected(self):
        extension = ProtocolExtension("org.example", "1", '{"x":1}')
        with self.assertRaises(ProtocolError):
            make_envelope(extensions=(extension, extension))

    def test_extension_payload_must_be_json_object(self):
        with self.assertRaises(ProtocolError):
            ProtocolExtension("org.example", "1", '["not","object"]')

    def test_delivery_acknowledgement_is_not_a_read_or_understanding_claim(self):
        receipt = DeliveryReceipt(
            "message-1", ReceiptKind.ACKNOWLEDGED, "instance-b",
            "2026-12-10T10:05:00Z",
        )
        self.assertEqual(receipt.kind, ReceiptKind.ACKNOWLEDGED)
        self.assertFalse(hasattr(receipt, "read"))
        self.assertFalse(hasattr(receipt, "understood"))

    def test_failed_receipt_requires_error_code(self):
        with self.assertRaises(ProtocolError):
            DeliveryReceipt(
                "message-1", ReceiptKind.FAILED, "instance-b",
                "2026-12-10T10:05:00Z",
            )

    def test_retryable_is_only_valid_for_failed_receipts(self):
        with self.assertRaises(ProtocolError):
            DeliveryReceipt(
                "message-1", ReceiptKind.DELIVERED, "instance-b",
                "2026-12-10T10:05:00Z", retryable=True,
            )


    def test_delivery_receipt_serializes_stage_without_semantic_claims(self):
        receipt = DeliveryReceipt(
            "message-1", ReceiptKind.DELIVERED, "instance-b",
            "2026-12-10T10:05:00Z",
        )
        data = receipt.to_dict()
        self.assertEqual(data["kind"], "delivered")
        self.assertEqual(data["message_id"], "message-1")
        self.assertNotIn("understood", data)
        self.assertNotIn("agreed", data)

    def test_delivery_receipt_is_immutable(self):
        receipt = DeliveryReceipt(
            "message-1", ReceiptKind.DELIVERED, "instance-b",
            "2026-12-10T10:05:00Z",
        )
        with self.assertRaises(FrozenInstanceError):
            receipt.message_id = "changed"

    def test_protocol_types_are_exported_from_package(self):
        from noema import ProtocolEnvelope as PublicEnvelope
        self.assertIs(PublicEnvelope, ProtocolEnvelope)


if __name__ == "__main__":
    unittest.main()
