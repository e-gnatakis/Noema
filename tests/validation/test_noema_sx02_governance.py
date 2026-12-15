import base64
import copy
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.noema_sx02_auth import signing_bytes
from tools.noema_sx02_governance import (
    GOVERNANCE_SCHEMA, GovernanceError, derive_governed_registry,
    sign_governance_event, compare_governance_histories,
)
from tools.noema_sx02_registry import ZERO_HASH


def public_bytes(key):
    return key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


def authority_entry(key_id, key):
    return {"key_id": key_id, "public_key": base64.b64encode(public_bytes(key)).decode()}


class RegistryGovernanceTests(unittest.TestCase):
    def setUp(self):
        self.context = "governance-test"
        self.keys = {f"a{i}": Ed25519PrivateKey.generate() for i in range(1, 4)}
        self.recovery = {f"r{i}": Ed25519PrivateKey.generate() for i in range(1, 3)}
        self.genesis = {
            "authorities": [authority_entry(k, v) for k, v in self.keys.items()],
            "threshold": 2,
            "recovery_authorities": [authority_entry(k, v) for k, v in self.recovery.items()],
            "recovery_threshold": 2,
        }
        self.history = {"schema": GOVERNANCE_SCHEMA, "context": self.context, "events": []}

    def append(self, kind, payload, signers, event_id):
        previous = ZERO_HASH
        if self.history["events"]:
            result = derive_governed_registry(self.history, self.context, self.genesis)
            previous = result["head_hash"]
        event = {"event_id": event_id, "seq": len(self.history["events"]) + 1,
                 "previous_hash": previous, "kind": kind, "participant_id": "system",
                 "payload": payload}
        self.history["events"].append(
            sign_governance_event(self.context, event, signers))

    def rotate_payload(self, keys, threshold=2):
        return {"authorities": [authority_entry(k, v) for k, v in keys.items()],
                "threshold": threshold}

    def test_genesis_requires_threshold_and_derives_snapshot(self):
        result = derive_governed_registry(self.history, self.context, self.genesis)
        self.assertEqual(result["latest_version"], 0)
        self.assertEqual(result["snapshots"][0]["threshold"], 2)
        self.assertEqual(len(result["snapshots"][0]["authorities"]), 3)

    def test_rotation_requires_old_authority_threshold(self):
        new = {f"b{i}": Ed25519PrivateKey.generate() for i in range(1, 4)}
        self.append("authority.rotate", self.rotate_payload(new), self.keys, "rotate-1")
        result = derive_governed_registry(self.history, self.context, self.genesis)
        self.assertEqual(result["snapshots"][1]["threshold"], 2)
        self.assertEqual({x["key_id"] for x in result["snapshots"][1]["authorities"]},
                         set(new))

    def test_new_authorities_sign_subsequent_events(self):
        new = {f"b{i}": Ed25519PrivateKey.generate() for i in range(1, 4)}
        self.append("authority.rotate", self.rotate_payload(new), self.keys, "rotate-1")
        self.append("authority.rotate", self.rotate_payload(self.keys), new, "rotate-back")
        result = derive_governed_registry(self.history, self.context, self.genesis)
        self.assertEqual({x["key_id"] for x in result["snapshots"][2]["authorities"]},
                         set(self.keys))

    def test_insufficient_threshold_rejected(self):
        self.append("authority.rotate", self.rotate_payload(self.keys), {"a1": self.keys["a1"]}, "bad-rotate")
        with self.assertRaisesRegex(GovernanceError, "lacks authority threshold"):
            derive_governed_registry(self.history, self.context, self.genesis)

    def test_emergency_recovery_uses_separate_recovery_threshold(self):
        replacement = {f"c{i}": Ed25519PrivateKey.generate() for i in range(1, 3)}
        new_recovery = {"r3": Ed25519PrivateKey.generate()}
        payload = {
            "authorities": [authority_entry(k, v) for k, v in replacement.items()],
            "threshold": 2,
            "recovery_authorities": [authority_entry(k, v) for k, v in new_recovery.items()],
            "recovery_threshold": 1,
        }
        self.append("authority.recover", payload, self.recovery, "recover-1")
        self.append("authority.rotate", self.rotate_payload(self.keys), replacement, "rotate-after-recovery")
        result = derive_governed_registry(self.history, self.context, self.genesis)
        self.assertEqual(result["snapshots"][1]["threshold"], 2)
        self.assertEqual(result["snapshots"][1]["recovery_threshold"], 1)
        self.assertEqual({x["key_id"] for x in result["snapshots"][2]["authorities"]},
                         set(self.keys))

    def test_wrong_signer_and_duplicate_signer_rejected(self):
        self.append("authority.rotate", self.rotate_payload(self.keys),
                    {"outsider": Ed25519PrivateKey.generate()}, "outsider")
        with self.assertRaisesRegex(GovernanceError, "untrusted authority"):
            derive_governed_registry(self.history, self.context, self.genesis)

    def test_valid_divergent_forks_are_reported_without_winner(self):
        left = {"schema": GOVERNANCE_SCHEMA, "context": self.context, "events": []}
        right = {"schema": GOVERNANCE_SCHEMA, "context": self.context, "events": []}
        left_keys = {"l1": Ed25519PrivateKey.generate(), "l2": Ed25519PrivateKey.generate()}
        right_keys = {"q1": Ed25519PrivateKey.generate(), "q2": Ed25519PrivateKey.generate()}
        left_event = {"event_id": "left-rotate", "seq": 1, "previous_hash": ZERO_HASH,
                      "kind": "authority.rotate", "participant_id": "system",
                      "payload": self.rotate_payload(left_keys)}
        right_event = {"event_id": "right-rotate", "seq": 1, "previous_hash": ZERO_HASH,
                       "kind": "authority.rotate", "participant_id": "system",
                       "payload": self.rotate_payload(right_keys)}
        left["events"].append(sign_governance_event(self.context, left_event, self.keys))
        right["events"].append(sign_governance_event(self.context, right_event, self.keys))
        report = compare_governance_histories(left, right, self.context, self.genesis)
        self.assertEqual(report["status"], "divergent_valid_forks")
        self.assertEqual(report["common_prefix_length"], 0)
        self.assertIsNone(report["automatic_winner"])

    def test_tampered_event_fails_signature_validation(self):
        self.append("authority.rotate", self.rotate_payload(self.keys), self.keys, "rotate")
        tampered = copy.deepcopy(self.history)
        tampered["events"][0]["payload"]["threshold"] = 1
        with self.assertRaisesRegex(GovernanceError, "invalid authority signature"):
            derive_governed_registry(tampered, self.context, self.genesis)

    def test_duplicate_authority_signature_cannot_satisfy_threshold(self):
        event = {"event_id": "duplicate-signer", "seq": 1,
                 "previous_hash": ZERO_HASH, "kind": "authority.rotate",
                 "participant_id": "system", "payload": self.rotate_payload(self.keys)}
        signed = sign_governance_event(self.context, event, self.keys)
        signed["auth"]["signatures"] = [signed["auth"]["signatures"][0]] * 2
        self.history["events"].append(signed)
        with self.assertRaisesRegex(GovernanceError, "must be unique"):
            derive_governed_registry(self.history, self.context, self.genesis)

    def test_recovery_threshold_cannot_be_met_by_normal_authorities(self):
        replacement = {f"c{i}": Ed25519PrivateKey.generate() for i in range(1, 3)}
        payload = {
            "authorities": [authority_entry(k, v) for k, v in replacement.items()],
            "threshold": 2,
            "recovery_authorities": [authority_entry(k, v) for k, v in self.recovery.items()],
            "recovery_threshold": 2,
        }
        self.append("authority.recover", payload, self.keys, "bad-recovery")
        with self.assertRaisesRegex(GovernanceError, "untrusted authority"):
            derive_governed_registry(self.history, self.context, self.genesis)


if __name__ == "__main__":
    unittest.main()
