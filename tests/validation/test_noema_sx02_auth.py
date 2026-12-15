import base64
import copy
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.noema_sx02_auth import (
    ParticipantAuthError, merge_authenticated_histories, signing_bytes,
    verify_authenticated_history,
)

def make_event(eid, actor, kind="assert", payload=None, parents=None):
    return {"event_id": eid, "parents": parents or [], "kind": kind, "item": "#x",
            "actor": actor, "source_act": "act-" + eid, "payload": payload or {}}

class AuthTests(unittest.TestCase):
    def setUp(self):
        self.keys = {name: Ed25519PrivateKey.generate() for name in ("alice", "bob", "mallory")}
        self.registry = {"schema": "NOEMA-PARTICIPANT-REGISTRY/0.1", "context": "ctx",
                         "registry_version": 1, "participants": {}}
        for name, private in self.keys.items():
            public = private.public_key().public_bytes(
                encoding=serialization.Encoding.Raw,
                format=serialization.PublicFormat.Raw)
            self.registry["participants"][name] = {
                "status": "active", "keys": {"key-1": {
                    "alg": "Ed25519", "status": "active",
                    "public_key": base64.b64encode(public).decode("ascii")}}}
        self.policy = {"schema": "NOEMA-AUTHORIZATION-POLICY/0.1", "context": "ctx",
                       "policy_version": 1, "required_participants": ["alice", "bob"],
                       "authorized_proposers": ["alice"]}
    def signed(self, event, signer=None):
        signer = signer or event["actor"]
        unsigned = copy.deepcopy(event)
        unsigned.pop("auth", None)
        sig = self.keys[signer].sign(signing_bytes("ctx", unsigned))
        unsigned["auth"] = {"alg": "Ed25519", "key_id": "key-1",
                            "signature": base64.b64encode(sig).decode("ascii")}
        return unsigned
    def history(self, *events):
        return {"schema": "NOEMA-CONTEXT-EVENTS/0.1", "context": "ctx", "events": list(events)}
    def test_policy_cannot_require_unregistered_participant(self):
        self.policy["required_participants"] = ["alice", "ghost"]
        with self.assertRaisesRegex(ParticipantAuthError, "policy references unknown"):
            verify_authenticated_history(self.history(), self.registry, self.policy)
    def test_malformed_actor_type_rejected(self):
        event = make_event("e1", "alice")
        event["actor"] = ["alice"]
        with self.assertRaisesRegex(ParticipantAuthError, "actor must be"):
            verify_authenticated_history(self.history(event), self.registry, self.policy)
    def test_valid_signed_event(self):
        result = verify_authenticated_history(self.history(self.signed(make_event("e1", "alice"))),
                                              self.registry, self.policy)
        self.assertTrue(result["authenticated"])
        self.assertEqual(result["verified_events"][0]["status"], "signature_valid_and_authorized")
    def test_missing_registry_fails_closed(self):
        with self.assertRaises(ParticipantAuthError):
            verify_authenticated_history(self.history(), None, self.policy)
    def test_missing_policy_fails_closed(self):
        with self.assertRaises(ParticipantAuthError):
            verify_authenticated_history(self.history(), self.registry, None)
    def test_unknown_participant_rejected(self):
        with self.assertRaisesRegex(ParticipantAuthError, "unknown participant"):
            verify_authenticated_history(self.history(self.signed(make_event("e1", "ghost"), signer="alice")),
                                          self.registry, self.policy)
    def test_actor_substitution_invalidates_signature(self):
        event = self.signed(make_event("e1", "alice"))
        event["actor"] = "bob"
        with self.assertRaisesRegex(ParticipantAuthError, "invalid signature"):
            verify_authenticated_history(self.history(event), self.registry, self.policy)
    def test_payload_mutation_invalidates_signature(self):
        event = self.signed(make_event("e1", "alice"))
        event["payload"]["changed"] = True
        with self.assertRaisesRegex(ParticipantAuthError, "invalid signature"):
            verify_authenticated_history(self.history(event), self.registry, self.policy)
    def test_context_replay_invalidates_signature(self):
        event = self.signed(make_event("e1", "alice"))
        replay = {"schema": "NOEMA-CONTEXT-EVENTS/0.1", "context": "other", "events": [event]}
        with self.assertRaisesRegex(ParticipantAuthError, "context mismatch"):
            verify_authenticated_history(replay, self.registry, self.policy)
    def test_revoked_key_rejected(self):
        event = self.signed(make_event("e1", "alice"))
        self.registry["participants"]["alice"]["keys"]["key-1"]["status"] = "revoked"
        with self.assertRaisesRegex(ParticipantAuthError, "revoked key"):
            verify_authenticated_history(self.history(event), self.registry, self.policy)
    def test_inactive_member_rejected(self):
        event = self.signed(make_event("e1", "alice"))
        self.registry["participants"]["alice"]["status"] = "inactive"
        with self.assertRaisesRegex(ParticipantAuthError, "inactive participant"):
            verify_authenticated_history(self.history(event), self.registry, self.policy)
    def test_wrong_signer_key_rejected(self):
        event = self.signed(make_event("e1", "alice"), signer="bob")
        with self.assertRaisesRegex(ParticipantAuthError, "invalid signature"):
            verify_authenticated_history(self.history(event), self.registry, self.policy)
    def test_malformed_signature_rejected(self):
        event = self.signed(make_event("e1", "alice"))
        event["auth"]["signature"] = "not-base64!"
        with self.assertRaisesRegex(ParticipantAuthError, "malformed base64"):
            verify_authenticated_history(self.history(event), self.registry, self.policy)
    def test_unauthorized_proposer_rejected(self):
        event = make_event("r1", "bob", "resolve", {"resolution": {
            "required_participants": ["alice", "bob"]}})
        with self.assertRaisesRegex(ParticipantAuthError, "not authorized to propose"):
            verify_authenticated_history(self.history(self.signed(event)), self.registry, self.policy)
    def test_policy_roster_mismatch_rejected(self):
        event = make_event("r1", "alice", "resolve", {"resolution": {
            "required_participants": ["alice"]}})
        with self.assertRaisesRegex(ParticipantAuthError, "do not match trusted policy"):
            verify_authenticated_history(self.history(self.signed(event)), self.registry, self.policy)
    def test_acceptor_outside_roster_rejected(self):
        event = self.signed(make_event("a1", "mallory", "accept_resolution"))
        with self.assertRaisesRegex(ParticipantAuthError, "not authorized to accept"):
            verify_authenticated_history(self.history(event), self.registry, self.policy)
    def test_unsigned_event_rejected(self):
        with self.assertRaisesRegex(ParticipantAuthError, "requires exact auth envelope"):
            verify_authenticated_history(self.history(make_event("e1", "alice")),
                                          self.registry, self.policy)
    def test_signed_merge_verifies_before_merge(self):
        left = self.history(self.signed(make_event("e1", "alice")))
        right = self.history(self.signed(make_event("e2", "bob")))
        merged = merge_authenticated_histories(left, right, self.registry, self.policy)
        self.assertEqual({e["event_id"] for e in merged["events"]}, {"e1", "e2"})
    def resolution_fixture(self, unsigned_bob_accept=False):
        base = make_event("base", "alice", payload={"v": 0})
        base["item"] = "#claim"
        rev_a = make_event("rev-a", "alice", "revise", {"v": 1}, ["base"])
        rev_b = make_event("rev-b", "bob", "revise", {"v": 2}, ["base"])
        for event in (rev_a, rev_b):
            event["item"] = "#claim"
        resolution = {"schema": "NOEMA-CONFLICT-RESOLUTION/0.1",
                      "conflict_event_ids": ["rev-a", "rev-b"],
                      "decision": "preserve_all",
                      "selected_event_ids": ["rev-a", "rev-b"],
                      "required_participants": ["alice", "bob"]}
        proposal = make_event("resolve-1", "alice", "resolve",
                              {"resolution": resolution}, ["rev-a", "rev-b"])
        proposal["item"] = "#claim"
        accept_a = make_event("accept-a", "alice", "accept_resolution",
                              {"resolution_event_id": "resolve-1", "decision": "preserve_all"},
                              ["resolve-1"])
        accept_a["item"] = "#claim"
        accept_b = make_event("accept-b", "bob", "accept_resolution",
                              {"resolution_event_id": "resolve-1", "decision": "preserve_all"},
                              ["resolve-1", "accept-a"])
        accept_b["item"] = "#claim"
        events = [self.signed(e) for e in (base, rev_a, rev_b, proposal, accept_a)]
        events.append(accept_b if unsigned_bob_accept else self.signed(accept_b))
        return self.history(*events), self.history(self.signed(base))
    def test_authenticated_resolution_requires_and_counts_signed_acceptances(self):
        left, right = self.resolution_fixture()
        merged = merge_authenticated_histories(left, right, self.registry, self.policy)
        self.assertEqual(merged["resolutions"][0]["status"], "accepted")
        self.assertEqual(merged["unresolved_concurrent_mutations"], [])
    def test_unsigned_resolution_acceptance_cannot_be_counted(self):
        left, right = self.resolution_fixture(unsigned_bob_accept=True)
        with self.assertRaisesRegex(ParticipantAuthError, "requires exact auth envelope"):
            merge_authenticated_histories(left, right, self.registry, self.policy)
    def test_float_is_rejected_by_canonical_profile(self):
        with self.assertRaisesRegex(ParticipantAuthError, "floating-point"):
            signing_bytes("ctx", {"value": 1.25})
    def test_signature_is_bound_to_event_id_and_parents(self):
        event = self.signed(make_event("e1", "alice"))
        event["event_id"] = "e2"
        with self.assertRaisesRegex(ParticipantAuthError, "invalid signature"):
            verify_authenticated_history(self.history(event), self.registry, self.policy)

if __name__ == "__main__":
    unittest.main()
