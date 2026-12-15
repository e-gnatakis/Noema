import base64
import copy
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.noema_sx02_auth import signing_bytes
from tools.noema_sx02_registry import (
    SCHEMA, ZERO_HASH, RegistryLifecycleError, derive_registry,
    possession_bytes, sign_authority_event,
)


def raw_public(key):
    return key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


class RegistryLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.context = "ctx"
        self.root = Ed25519PrivateKey.generate()
        self.root_public = raw_public(self.root)
        self.root_id = "root-1"
        self.alice_key = Ed25519PrivateKey.generate()
        self.history = {"schema": SCHEMA, "context": self.context, "events": []}

    def event(self, kind, participant_id, payload, event_id):
        return {"event_id": event_id, "seq": len(self.history["events"]) + 1,
                "previous_hash": self.head_hash(), "kind": kind,
                "participant_id": participant_id, "payload": payload}

    def head_hash(self):
        if not self.history["events"]:
            return ZERO_HASH
        event = self.history["events"][-1]
        unsigned = {k: v for k, v in event.items() if k != "auth"}
        signature = base64.b64decode(event["auth"]["signature"])
        return __import__("hashlib").sha256(
            signing_bytes(self.context, unsigned) + signature).hexdigest()

    def append(self, event):
        self.history["events"].append(
            sign_authority_event(self.context, event, self.root, self.root_id))

    def register_alice(self):
        public = raw_public(self.alice_key)
        event = self.event("participant.register", "alice", {
            "key_id": "alice-k1", "public_key": base64.b64encode(public).decode()
        }, "register-alice")
        event["payload"]["proof_of_possession"] = base64.b64encode(
            self.alice_key.sign(possession_bytes(self.context, event))).decode()
        self.append(event)

    def derive(self, history=None, context=None, root=None):
        return derive_registry(history or self.history, context or self.context,
                               self.root_id, root or self.root_public)

    def test_valid_registration_derives_versioned_snapshot(self):
        self.register_alice()
        result = self.derive()
        self.assertEqual(result["latest_version"], 1)
        self.assertEqual(result["snapshots"][1]["participants"]["alice"]["status"], "active")
        self.assertEqual(result["snapshots"][1]["participants"]["alice"]["keys"]["alice-k1"]["status"], "active")

    def test_wrong_pinned_root_rejected(self):
        self.register_alice()
        with self.assertRaisesRegex(RegistryLifecycleError, "invalid authority signature"):
            self.derive(root=raw_public(Ed25519PrivateKey.generate()))

    def test_payload_tampering_invalidates_authority_signature(self):
        self.register_alice()
        tampered = copy.deepcopy(self.history)
        tampered["events"][0]["participant_id"] = "mallory"
        with self.assertRaisesRegex(RegistryLifecycleError, "invalid authority signature"):
            self.derive(history=tampered)

    def test_broken_predecessor_hash_rejected(self):
        self.register_alice()
        self.history["events"][0]["previous_hash"] = "f" * 64
        with self.assertRaisesRegex(RegistryLifecycleError, "broken predecessor"):
            self.derive()

    def test_registration_requires_proof_of_possession(self):
        event = self.event("participant.register", "alice", {
            "key_id": "alice-k1",
            "public_key": base64.b64encode(raw_public(self.alice_key)).decode(),
            "proof_of_possession": base64.b64encode(b"x" * 64).decode(),
        }, "register-alice")
        self.append(event)
        with self.assertRaisesRegex(RegistryLifecycleError, "invalid proof-of-possession signature"):
            self.derive()

    def test_rotation_requires_old_and_new_key_proofs_and_preserves_history(self):
        self.register_alice()
        old_key = self.alice_key
        new_key = Ed25519PrivateKey.generate()
        event = self.event("key.rotate", "alice", {
            "key_id": "alice-k2",
            "public_key": base64.b64encode(raw_public(new_key)).decode(),
            "old_key_id": "alice-k1",
        }, "rotate-alice")
        statement = possession_bytes(self.context, event)
        event["payload"]["proof_of_possession"] = base64.b64encode(new_key.sign(statement)).decode()
        event["payload"]["old_key_proof"] = base64.b64encode(old_key.sign(statement)).decode()
        self.append(event)
        result = self.derive()
        before = result["snapshots"][1]["participants"]["alice"]["keys"]
        after = result["snapshots"][2]["participants"]["alice"]["keys"]
        self.assertEqual(before["alice-k1"]["status"], "active")
        self.assertEqual(after["alice-k1"]["status"], "revoked")
        self.assertEqual(after["alice-k2"]["status"], "active")

    def test_key_revocation_is_prospective_in_historical_snapshots(self):
        self.register_alice()
        self.append(self.event("key.revoke", "alice", {"key_id": "alice-k1"}, "revoke-k1"))
        result = self.derive()
        self.assertEqual(result["snapshots"][1]["participants"]["alice"]["keys"]["alice-k1"]["status"], "active")
        self.assertEqual(result["snapshots"][2]["participants"]["alice"]["keys"]["alice-k1"]["status"], "revoked")

    def test_membership_deactivation_and_reactivation_are_append_only(self):
        self.register_alice()
        self.append(self.event("participant.deactivate", "alice", {}, "deactivate-alice"))
        self.append(self.event("participant.reactivate", "alice", {}, "reactivate-alice"))
        result = self.derive()
        self.assertEqual(result["snapshots"][1]["participants"]["alice"]["status"], "active")
        self.assertEqual(result["snapshots"][2]["participants"]["alice"]["status"], "inactive")
        self.assertEqual(result["snapshots"][3]["participants"]["alice"]["status"], "active")
        self.assertEqual(len(self.history["events"]), 3)

    def test_cross_context_replay_rejected(self):
        self.register_alice()
        with self.assertRaisesRegex(RegistryLifecycleError, "context mismatch"):
            self.derive(context="other")

    def test_sequence_gap_rejected(self):
        self.register_alice()
        self.history["events"][0]["seq"] = 2
        with self.assertRaisesRegex(RegistryLifecycleError, "contiguous"):
            self.derive()

    def test_boolean_sequence_is_not_an_integer_sequence_number(self):
        self.register_alice()
        self.history["events"][0]["seq"] = True
        with self.assertRaisesRegex(RegistryLifecycleError, "contiguous"):
            self.derive()

    def test_non_string_event_kind_fails_closed(self):
        self.register_alice()
        self.history["events"][0]["kind"] = ["participant.register"]
        with self.assertRaisesRegex(RegistryLifecycleError, "unknown lifecycle event kind"):
            self.derive()

    def test_non_string_key_id_fails_closed(self):
        event = self.event("participant.register", "alice", {
            "key_id": ["bad"],
            "public_key": base64.b64encode(raw_public(self.alice_key)).decode(),
        }, "register-alice")
        event["payload"]["proof_of_possession"] = base64.b64encode(
            self.alice_key.sign(possession_bytes(self.context, event))).decode()
        self.append(event)
        with self.assertRaisesRegex(RegistryLifecycleError, "key_id must be non-empty"):
            self.derive()


if __name__ == "__main__":
    unittest.main()
