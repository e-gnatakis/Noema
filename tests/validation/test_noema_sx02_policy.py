import base64
import copy
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.noema_sx02_auth import signing_bytes
from tools.noema_sx02_governance import GOVERNANCE_SCHEMA, sign_governance_event
from tools.noema_sx02_policy import (
    POLICY_HISTORY_SCHEMA, PolicyHistoryError, derive_policy_history,
    sign_policy_event, verify_policy_bound_history,
)
from tools.noema_sx02_registry import ZERO_HASH


def raw_public(key):
    return key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


def authority_entry(key_id, key):
    return {"key_id": key_id, "public_key": base64.b64encode(raw_public(key)).decode()}


class PolicyHistoryTests(unittest.TestCase):
    def setUp(self):
        self.context = "policy-test"
        self.authorities = {f"a{i}": Ed25519PrivateKey.generate() for i in range(1, 4)}
        self.governance_genesis = {
            "authorities": [authority_entry(k, v) for k, v in self.authorities.items()],
            "threshold": 2,
            "recovery_authorities": [authority_entry(k, v) for k, v in self.authorities.items()],
            "recovery_threshold": 2,
        }
        self.governance = {"schema": GOVERNANCE_SCHEMA, "context": self.context, "events": []}
        self.genesis_policy = {
            "required_participants": ["alice", "bob"],
            "authorized_proposers": ["alice"],
            "permissions": {
                "resolve": ["alice"], "accept_resolution": ["alice", "bob"],
                "note": ["alice", "bob"],
            },
        }
        self.policy_history = {
            "schema": POLICY_HISTORY_SCHEMA, "context": self.context, "events": [],
        }
        self.participant_keys = {
            "alice": Ed25519PrivateKey.generate(), "bob": Ed25519PrivateKey.generate(),
            "mallory": Ed25519PrivateKey.generate(),
        }
        self.registry = {
            "schema": "NOEMA-PARTICIPANT-REGISTRY/0.1", "context": self.context,
            "registry_version": 1, "participants": {},
        }
        for participant, key in self.participant_keys.items():
            self.registry["participants"][participant] = {
                "status": "active", "keys": {"k1": {
                    "alg": "Ed25519", "status": "active",
                    "public_key": base64.b64encode(raw_public(key)).decode(),
                }},
            }

    def policy_ref(self, version=1):
        derived = derive_policy_history(
            self.policy_history, self.context, self.genesis_policy,
            self.governance, self.governance_genesis)
        return {"version": version, "hash": derived["snapshot_hashes"][version]}

    def append_policy_update(self, payload, event_id="policy-2", governance_sequence=0):
        derived = derive_policy_history(
            self.policy_history, self.context, self.genesis_policy,
            self.governance, self.governance_genesis)
        event = {
            "event_id": event_id, "seq": len(self.policy_history["events"]) + 1,
            "previous_hash": derived["head_hash"], "kind": "policy.update",
            "governance_ref": {
                "sequence": governance_sequence,
                "hash": ZERO_HASH if governance_sequence == 0 else "not-used",
            },
            "payload": payload,
        }
        self.policy_history["events"].append(
            sign_policy_event(self.context, event, self.authorities))

    def signed(self, event):
        unsigned = copy.deepcopy(event)
        unsigned.pop("auth", None)
        signature = self.participant_keys[event["actor"]].sign(
            signing_bytes(self.context, unsigned))
        unsigned["auth"] = {
            "alg": "Ed25519", "key_id": "k1",
            "signature": base64.b64encode(signature).decode(),
        }
        return unsigned

    def event(self, event_id, actor, kind="note", payload=None, version=1):
        return self.signed({
            "event_id": event_id, "actor": actor, "kind": kind,
            "item": "#x", "source_act": "act-" + event_id, "parents": [],
            "payload": payload or {}, "policy_ref": self.policy_ref(version),
        })

    def history(self, *events):
        return {"schema": "NOEMA-CONTEXT-EVENTS/0.1",
                "context": self.context, "events": list(events)}

    def test_genesis_policy_is_version_one_and_hash_pinned(self):
        derived = derive_policy_history(
            self.policy_history, self.context, self.genesis_policy,
            self.governance, self.governance_genesis)
        self.assertEqual(derived["latest_version"], 1)
        self.assertEqual(derived["snapshot_hashes"][1], self.policy_ref()["hash"])

    def test_policy_update_advances_version_and_preserves_old_snapshot(self):
        changed = copy.deepcopy(self.genesis_policy)
        changed["authorized_proposers"] = ["bob"]
        changed["permissions"]["resolve"] = ["bob"]
        self.append_policy_update(changed)
        derived = derive_policy_history(
            self.policy_history, self.context, self.genesis_policy,
            self.governance, self.governance_genesis)
        self.assertEqual(derived["latest_version"], 2)
        self.assertEqual(derived["snapshots"][1]["authorized_proposers"], ["alice"])
        self.assertEqual(derived["snapshots"][2]["authorized_proposers"], ["bob"])
        self.assertNotEqual(derived["snapshot_hashes"][1], derived["snapshot_hashes"][2])

    def test_policy_update_requires_governance_threshold(self):
        event = {
            "event_id": "policy-2", "seq": 1,
            "previous_hash": self.policy_ref()["hash"], "kind": "policy.update",
            "governance_ref": {"sequence": 0, "hash": ZERO_HASH},
            "payload": self.genesis_policy,
        }
        signed = sign_policy_event(self.context, event, {"a1": self.authorities["a1"]})
        self.policy_history["events"].append(signed)
        with self.assertRaisesRegex(PolicyHistoryError, "lacks policy authority threshold"):
            derive_policy_history(
                self.policy_history, self.context, self.genesis_policy,
                self.governance, self.governance_genesis)

    def test_governance_snapshot_hash_mismatch_rejected(self):
        event = {
            "event_id": "policy-2", "seq": 1,
            "previous_hash": self.policy_ref()["hash"], "kind": "policy.update",
            "governance_ref": {"sequence": 0, "hash": "f" * 64},
            "payload": self.genesis_policy,
        }
        self.policy_history["events"].append(
            sign_policy_event(self.context, event, self.authorities))
        with self.assertRaisesRegex(PolicyHistoryError, "governance snapshot reference mismatch"):
            derive_policy_history(
                self.policy_history, self.context, self.genesis_policy,
                self.governance, self.governance_genesis)

    def test_unknown_policy_version_rejected(self):
        bad = self.event("e1", "alice")
        bad["policy_ref"]["version"] = 99
        with self.assertRaisesRegex(PolicyHistoryError, "snapshot reference mismatch"):
            verify_policy_bound_history(
                self.history(bad), self.registry, self.policy_history,
                self.genesis_policy, self.governance, self.governance_genesis)

    def test_policy_hash_mismatch_rejected(self):
        bad = self.event("e1", "alice")
        bad["policy_ref"]["hash"] = "0" * 64
        with self.assertRaisesRegex(PolicyHistoryError, "snapshot reference mismatch"):
            verify_policy_bound_history(
                self.history(bad), self.registry, self.policy_history,
                self.genesis_policy, self.governance, self.governance_genesis)

    def test_permission_change_is_applied_to_later_events(self):
        changed = copy.deepcopy(self.genesis_policy)
        changed["permissions"]["note"] = ["bob"]
        self.append_policy_update(changed)
        alice_event = self.event("e1", "alice", version=2)
        with self.assertRaisesRegex(PolicyHistoryError, "lacks permission"):
            verify_policy_bound_history(
                self.history(alice_event), self.registry, self.policy_history,
                self.genesis_policy, self.governance, self.governance_genesis)

    def test_pending_resolution_keeps_historical_policy_after_update(self):
        proposal_payload = {"resolution": {
            "required_participants": ["alice", "bob"], "decision": "preserve_all",
        }}
        proposal = self.event("proposal", "alice", "resolve", proposal_payload, version=1)
        self.append_policy_update({
            "required_participants": ["alice"],
            "authorized_proposers": ["bob"],
            "permissions": {
                "resolve": ["bob"], "accept_resolution": ["alice"], "note": ["bob"],
            },
        })
        acceptance = self.event("accept-bob", "bob", "accept_resolution", {
            "resolution_event_id": "proposal", "decision": "preserve_all",
        }, version=1)
        result = verify_policy_bound_history(
            self.history(proposal, acceptance), self.registry, self.policy_history,
            self.genesis_policy, self.governance, self.governance_genesis)
        self.assertEqual(result["resolutions"][0]["status"], "pending")
        self.assertEqual(result["resolutions"][0]["policy_version"], 1)

    def test_acceptance_cannot_switch_to_new_policy(self):
        proposal = self.event("proposal", "alice", "resolve", {"resolution": {
            "required_participants": ["alice", "bob"], "decision": "preserve_all",
        }})
        self.append_policy_update(self.genesis_policy)
        acceptance = self.event("accept-bob", "bob", "accept_resolution", {
            "resolution_event_id": "proposal", "decision": "preserve_all",
        }, version=2)
        with self.assertRaisesRegex(PolicyHistoryError, "proposal's historical policy"):
            verify_policy_bound_history(
                self.history(proposal, acceptance), self.registry, self.policy_history,
                self.genesis_policy, self.governance, self.governance_genesis)

    def test_old_policy_acceptance_can_complete_after_policy_update(self):
        proposal = self.event("proposal", "alice", "resolve", {"resolution": {
            "required_participants": ["alice", "bob"], "decision": "preserve_all",
        }})
        self.append_policy_update({
            "required_participants": ["alice"],
            "authorized_proposers": ["bob"],
            "permissions": {
                "resolve": ["bob"], "accept_resolution": ["alice"], "note": ["bob"],
            },
        })
        accept_a = self.event("accept-a", "alice", "accept_resolution", {
            "resolution_event_id": "proposal", "decision": "preserve_all",
        }, version=1)
        accept_b = self.event("accept-b", "bob", "accept_resolution", {
            "resolution_event_id": "proposal", "decision": "preserve_all",
        }, version=1)
        result = verify_policy_bound_history(
            self.history(proposal, accept_a, accept_b), self.registry,
            self.policy_history, self.genesis_policy,
            self.governance, self.governance_genesis)
        self.assertEqual(result["resolutions"][0]["status"], "accepted")


    def test_policy_update_cannot_use_stale_governance_authorities(self):
        rotated = {f"b{i}": Ed25519PrivateKey.generate() for i in range(1, 4)}
        governance_event = {
            "event_id": "authority-rotate", "seq": 1,
            "previous_hash": ZERO_HASH, "kind": "authority.rotate",
            "participant_id": "system",
            "payload": {
                "authorities": [authority_entry(k, v) for k, v in rotated.items()],
                "threshold": 2,
            },
        }
        self.governance["events"].append(
            sign_governance_event(self.context, governance_event, self.authorities))
        self.append_policy_update(self.genesis_policy)
        with self.assertRaisesRegex(PolicyHistoryError, "latest verified governance snapshot"):
            derive_policy_history(
                self.policy_history, self.context, self.genesis_policy,
                self.governance, self.governance_genesis)

    def test_policy_payload_must_preserve_required_permissions(self):
        bad = copy.deepcopy(self.genesis_policy)
        bad["permissions"]["accept_resolution"] = ["alice"]
        with self.assertRaisesRegex(PolicyHistoryError, "required participants must be permitted"):
            self.append_policy_update(bad)
            derive_policy_history(
                self.policy_history, self.context, self.genesis_policy,
                self.governance, self.governance_genesis)


if __name__ == "__main__":
    unittest.main()
