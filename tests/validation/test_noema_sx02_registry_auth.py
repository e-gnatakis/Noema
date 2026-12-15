import base64
import copy
import hashlib
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.noema_sx02_auth import (
    ParticipantAuthError, signing_bytes,
    verify_authenticated_history_with_lifecycle,
)
from tools.noema_sx02_registry import (
    SCHEMA, ZERO_HASH, possession_bytes, sign_authority_event,
)


def raw_public(key):
    return key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


class HistoricalRegistryAuthTests(unittest.TestCase):
    def setUp(self):
        self.context = "ctx"
        self.root = Ed25519PrivateKey.generate()
        self.root_public = raw_public(self.root)
        self.participant_key = Ed25519PrivateKey.generate()
        self.registry_history = {"schema": SCHEMA, "context": self.context, "events": []}
        self.policy = {"schema": "NOEMA-AUTHORIZATION-POLICY/0.1",
                       "context": self.context, "policy_version": 1,
                       "required_participants": ["alice"],
                       "authorized_proposers": ["alice"]}
        self.register()

    def register(self):
        public = raw_public(self.participant_key)
        event = {"event_id": "reg-alice", "seq": 1, "previous_hash": ZERO_HASH,
                 "kind": "participant.register", "participant_id": "alice",
                 "payload": {"key_id": "alice-k1",
                             "public_key": base64.b64encode(public).decode()}}
        event["payload"]["proof_of_possession"] = base64.b64encode(
            self.participant_key.sign(possession_bytes(self.context, event))).decode()
        self.registry_history["events"].append(
            sign_authority_event(self.context, event, self.root, "root-1"))

    def registry_head(self):
        event = self.registry_history["events"][-1]
        unsigned = {k: v for k, v in event.items() if k != "auth"}
        sig = base64.b64decode(event["auth"]["signature"])
        return hashlib.sha256(signing_bytes(self.context, unsigned) + sig).hexdigest()

    def revoke_key(self):
        event = {"event_id": "revoke-alice-k1", "seq": 2,
                 "previous_hash": self.registry_head(), "kind": "key.revoke",
                 "participant_id": "alice", "payload": {"key_id": "alice-k1"}}
        self.registry_history["events"].append(
            sign_authority_event(self.context, event, self.root, "root-1"))

    def signed_history(self, sequence=1, snapshot_hash=None, policy_version=1):
        event = {"event_id": "act-1", "parents": [], "kind": "assert",
                 "item": "#x", "actor": "alice", "source_act": "source-1",
                 "payload": {"claim": "x"},
                 "registry_ref": {"sequence": sequence,
                                  "hash": snapshot_hash or self.registry_head()},
                 "policy_version": policy_version}
        signature = self.participant_key.sign(signing_bytes(self.context, event))
        event["auth"] = {"alg": "Ed25519", "key_id": "alice-k1",
                         "signature": base64.b64encode(signature).decode()}
        return {"schema": "NOEMA-CONTEXT-EVENTS/0.1",
                "context": self.context, "events": [event]}

    def verify(self, history):
        return verify_authenticated_history_with_lifecycle(
            history, self.registry_history, self.policy, "root-1", self.root_public)

    def test_event_authenticates_against_named_registry_snapshot(self):
        result = self.verify(self.signed_history())
        self.assertTrue(result["authenticated"])
        self.assertEqual(result["schema"], "NOEMA-AUTHENTICATION-RESULT/0.2")
        self.assertEqual(len(result["verified_events"]), 1)

    def test_wrong_snapshot_hash_rejected(self):
        with self.assertRaisesRegex(ParticipantAuthError, "snapshot reference mismatch"):
            self.verify(self.signed_history(snapshot_hash="f" * 64))

    def test_unknown_snapshot_sequence_rejected(self):
        with self.assertRaisesRegex(ParticipantAuthError, "snapshot reference mismatch"):
            self.verify(self.signed_history(sequence=99))

    def test_later_revocation_does_not_erase_historical_validity(self):
        first_hash = self.registry_head()
        self.revoke_key()
        result = self.verify(self.signed_history(sequence=1, snapshot_hash=first_hash))
        self.assertTrue(result["authenticated"])

    def test_revoked_key_fails_against_later_snapshot(self):
        self.revoke_key()
        with self.assertRaisesRegex(ParticipantAuthError, "revoked key"):
            self.verify(self.signed_history(sequence=2, snapshot_hash=self.registry_head()))

    def test_policy_version_is_bound_and_checked(self):
        with self.assertRaisesRegex(ParticipantAuthError, "policy version mismatch"):
            self.verify(self.signed_history(policy_version=2))

    def test_registry_reference_is_required(self):
        history = self.signed_history()
        event = history["events"][0]
        event.pop("registry_ref")
        event.pop("auth")
        event["auth"] = {"alg": "Ed25519", "key_id": "alice-k1",
                         "signature": base64.b64encode(
                             self.participant_key.sign(signing_bytes(self.context, event))).decode()}
        with self.assertRaisesRegex(ParticipantAuthError, "requires exact registry_ref"):
            self.verify(history)


if __name__ == "__main__":
    unittest.main()
