import json
import tempfile
import unittest
from pathlib import Path

from noema.events import LexicalEventError, LexicalEventStore


class LexicalEventStoreTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.store = LexicalEventStore(self.temporary.name)

    def proposal(self):
        return self.store.record(
            "proposal",
            "alice",
            {
                "proposal_id": "p-1",
                "proposer_id": "alice",
                "lemma": "φωτό",
                "language": "el",
                "sense_id": "s-1",
                "gloss": "a brief insight",
            },
        )

    def response_data(self, proposal_id, response_type):
        if response_type == "adoption":
            return {
                "adoption_id": "a-1",
                "proposal_event_id": proposal_id,
                "adopter_id": "bob",
                "lexicon_id": "lex-bob",
                "lexicon_revision_id": "a" * 64,
            }
        if response_type == "adaptation":
            return {
                "adaptation_id": "adapt-1",
                "proposal_event_id": proposal_id,
                "adapter_id": "carol",
                "lexicon_id": "lex-carol",
                "lexicon_revision_id": "b" * 64,
                "adapted_sense_id": "s-carol",
                "adapted_gloss": "a moment of clarity",
            }
        return {
            "contestation_id": "c-1",
            "proposal_event_id": proposal_id,
            "challenger_id": "dave",
            "reason": "The proposed gloss is too broad.",
        }

    def test_proposal_and_independent_responses_coexist(self):
        proposal = self.proposal()
        adoption = self.store.record(
            "adoption", "bob", self.response_data(proposal, "adoption"),
            parent_event_ids=(proposal,),
        )
        adaptation = self.store.record(
            "adaptation", "carol", self.response_data(proposal, "adaptation"),
            parent_event_ids=(proposal,),
        )
        contestation = self.store.record(
            "contestation", "dave", self.response_data(proposal, "contestation"),
            parent_event_ids=(proposal,),
        )
        self.assertEqual(self.store.load(adoption)["event_type"], "adoption")
        self.assertEqual(self.store.load(adaptation)["event_type"], "adaptation")
        self.assertEqual(self.store.load(contestation)["event_type"], "contestation")
        self.assertEqual(self.store.verify_history(adaptation), (proposal, adaptation))
        self.assertEqual(self.store.load(proposal)["data"]["gloss"], "a brief insight")

    def test_identical_event_is_idempotent(self):
        proposal = self.proposal()
        duplicate = self.store.record(
            "proposal", "alice",
            {
                "proposal_id": "p-1", "proposer_id": "alice",
                "lemma": "φωτό", "language": "el",
                "sense_id": "s-1", "gloss": "a brief insight",
            },
        )
        self.assertEqual(proposal, duplicate)

    def test_response_requires_proposal_as_parent(self):
        proposal = self.proposal()
        with self.assertRaises(LexicalEventError):
            self.store.record(
                "adoption", "bob", self.response_data(proposal, "adoption")
            )

    def test_response_cannot_reference_non_proposal_event(self):
        proposal = self.proposal()
        adoption = self.store.record(
            "adoption", "bob", self.response_data(proposal, "adoption"),
            parent_event_ids=(proposal,),
        )
        invalid = self.response_data(adoption, "contestation")
        with self.assertRaises(LexicalEventError):
            self.store.record("contestation", "dave", invalid, parent_event_ids=(adoption,))

    def test_actor_claim_must_match_payload_actor(self):
        data = self.response_data("a" * 64, "adoption")
        with self.assertRaises(LexicalEventError):
            self.store.record("adoption", "mallory", data)

    def test_unsupported_event_type_is_rejected(self):
        with self.assertRaises(LexicalEventError):
            self.store.record("global-consensus", "alice", {})

    def test_tampering_is_detected(self):
        event_id = self.proposal()
        path = Path(self.temporary.name) / f"{event_id}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        record["data"]["gloss"] = "rewritten meaning"
        path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(LexicalEventError):
            self.store.load(event_id)

    def test_truncated_record_is_reported_as_corrupt(self):
        event_id = self.proposal()
        path = Path(self.temporary.name) / f"{event_id}.json"
        path.write_text("{", encoding="utf-8")
        with self.assertRaises(LexicalEventError):
            self.store.load(event_id)

    def test_missing_parent_is_detected_during_history_verification(self):
        proposal = self.proposal()
        response = self.store.record(
            "adoption", "bob", self.response_data(proposal, "adoption"),
            parent_event_ids=(proposal,),
        )
        (Path(self.temporary.name) / f"{proposal}.json").unlink()
        with self.assertRaises(LexicalEventError):
            self.store.verify_history(response)

    def test_duplicate_parent_ids_are_rejected(self):
        proposal = self.proposal()
        with self.assertRaises(LexicalEventError):
            self.store.record(
                "adoption", "bob", self.response_data(proposal, "adoption"),
                parent_event_ids=(proposal, proposal),
            )


if __name__ == "__main__":
    unittest.main()
