import hashlib
import json
import random
import tempfile
import unittest
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from unittest.mock import patch
from pathlib import Path

from noema.events import LexicalEventError, LexicalEventStore


def _record_event_in_process(directory, data):
    return LexicalEventStore(directory).record("proposal", "alice", data)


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

    def test_non_string_event_type_is_rejected_cleanly(self):
        with self.assertRaises(LexicalEventError):
            self.store.record([], "alice", {})

    def test_non_string_parent_id_is_rejected_cleanly(self):
        with self.assertRaises(LexicalEventError):
            self.store.record(
                "proposal", "alice", {
                    "proposal_id": "p-invalid", "proposer_id": "alice",
                    "lemma": "x", "language": "en",
                    "sense_id": "s-invalid", "gloss": "test",
                }, parent_event_ids=([],),
            )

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

    def test_author_can_retract_own_event_without_erasing_responses(self):
        proposal = self.proposal()
        adoption = self.store.record(
            "adoption", "bob", self.response_data(proposal, "adoption"),
            parent_event_ids=(proposal,),
        )
        withdrawal = self.store.record(
            "withdrawal", "alice",
            {
                "withdrawal_id": "w-1",
                "target_event_id": proposal,
                "withdrawer_id": "alice",
                "reason": "I no longer stand behind this proposal.",
            },
            parent_event_ids=(proposal,),
        )
        self.assertEqual(self.store.load(withdrawal)["event_type"], "withdrawal")
        self.assertEqual(self.store.load(proposal)["event_type"], "proposal")
        self.assertEqual(self.store.load(adoption)["event_type"], "adoption")
        self.assertEqual(
            self.store.verify_history(withdrawal), (proposal, withdrawal)
        )

    def test_participant_cannot_retract_another_participants_event(self):
        proposal = self.proposal()
        with self.assertRaises(LexicalEventError):
            self.store.record(
                "withdrawal", "bob",
                {
                    "withdrawal_id": "w-2",
                    "target_event_id": proposal,
                    "withdrawer_id": "bob",
                    "reason": "Attempted third-party retraction.",
                },
                parent_event_ids=(proposal,),
            )

    def test_withdrawal_cannot_target_another_withdrawal(self):
        proposal = self.proposal()
        withdrawal = self.store.record(
            "withdrawal", "alice",
            {
                "withdrawal_id": "w-3",
                "target_event_id": proposal,
                "withdrawer_id": "alice",
                "reason": "Retract proposal.",
            },
            parent_event_ids=(proposal,),
        )
        with self.assertRaises(LexicalEventError):
            self.store.record(
                "withdrawal", "alice",
                {
                    "withdrawal_id": "w-4",
                    "target_event_id": withdrawal,
                    "withdrawer_id": "alice",
                    "reason": "Attempt to retract the retraction.",
                },
                parent_event_ids=(withdrawal,),
            )

    def test_oversized_event_is_rejected_before_write(self):
        with self.assertRaises(LexicalEventError):
            self.store.record(
                "proposal",
                "alice",
                {
                    "proposal_id": "p-large",
                    "proposer_id": "alice",
                    "lemma": "x",
                    "language": "en",
                    "sense_id": "s-large",
                    "gloss": "x" * 1_000_001,
                },
            )

    def test_oversized_existing_event_is_rejected_before_read(self):
        event_id = self.proposal()
        path = Path(self.temporary.name) / f"{event_id}.json"
        path.write_bytes(path.read_bytes() + b" " * 1_000_001)
        with self.assertRaises(LexicalEventError):
            self.store.load(event_id)

    def test_symlinked_event_record_is_rejected(self):
        event_id = self.proposal()
        path = Path(self.temporary.name) / f"{event_id}.json"
        outside = Path(self.temporary.name) / "outside-event.json"
        path.replace(outside)
        path.symlink_to(outside)
        with self.assertRaises(LexicalEventError):
            self.store.load(event_id)

    def test_idempotent_record_bounds_reads_of_existing_records(self):
        event_id = self.proposal()
        path = Path(self.temporary.name) / f"{event_id}.json"
        path.write_bytes(b"x" * 1_000_001)
        with self.assertRaises(LexicalEventError):
            self.proposal()

    def test_excessive_parent_generator_is_bounded(self):
        with self.assertRaises(LexicalEventError):
            self.store.record(
                "proposal",
                "alice",
                {
                    "proposal_id": "p-parents",
                    "proposer_id": "alice",
                    "lemma": "x",
                    "language": "en",
                    "sense_id": "s-parents",
                    "gloss": "test",
                },
                parent_event_ids=(str(index) for index in range(10_000_000)),
            )

    def test_deeply_nested_json_is_reported_as_corrupt(self):
        event_id = self.proposal()
        path = Path(self.temporary.name) / f"{event_id}.json"
        path.write_text('{"x":' * 1_200 + "0" + "}" * 1_200, encoding="utf-8")
        with self.assertRaises(LexicalEventError):
            self.store.load(event_id)

    def test_event_history_verification_handles_deep_dag(self):
        proposal = self.proposal()
        previous = proposal
        total = 1_050
        for index in range(total):
            data = {
                "adoption_id": f"adoption-{index}",
                "proposal_event_id": proposal,
                "adopter_id": "bob",
                "lexicon_id": "lex-bob",
                "lexicon_revision_id": "a" * 64,
            }
            parents = (proposal,) if previous == proposal else (proposal, previous)
            previous = self.store.record(
                "adoption",
                "bob",
                data,
                parent_event_ids=parents,
            )
        history = self.store.verify_history(previous)
        self.assertEqual(len(history), total + 1)
        self.assertEqual(history[0], proposal)
        self.assertEqual(history[-1], previous)

    def test_parent_reference_limit_is_enforced(self):
        with self.assertRaises(LexicalEventError):
            self.store.record(
                "proposal",
                "alice",
                {
                    "proposal_id": "p-parent-cap",
                    "proposer_id": "alice",
                    "lemma": "x",
                    "language": "en",
                    "sense_id": "s-parent-cap",
                    "gloss": "test",
                },
                parent_event_ids=(str(index) for index in range(1_025)),
            )

    def test_unhashable_event_type_in_valid_digest_record_is_rejected(self):
        payload = {
            "schema_version": 1,
            "event_type": [],
            "actor_id": "alice",
            "data": {},
            "parent_event_ids": [],
        }
        canonical = json.dumps(
            payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        event_id = hashlib.sha256(canonical).hexdigest()
        record = {"event_id": event_id, **payload}
        (Path(self.temporary.name) / f"{event_id}.json").write_text(
            json.dumps(record), encoding="utf-8"
        )
        with self.assertRaises(LexicalEventError):
            self.store.load(event_id)

    def test_boolean_schema_version_is_rejected_even_though_true_equals_one(self):
        payload = {
            "schema_version": True,
            "event_type": "proposal",
            "actor_id": "alice",
            "data": {
                "proposal_id": "p-schema",
                "proposer_id": "alice",
                "lemma": "x",
                "language": "en",
                "sense_id": "s-schema",
                "gloss": "test",
            },
            "parent_event_ids": [],
        }
        canonical = json.dumps(
            payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        event_id = hashlib.sha256(canonical).hexdigest()
        record = {"event_id": event_id, **payload}
        (Path(self.temporary.name) / f"{event_id}.json").write_text(
            json.dumps(record), encoding="utf-8"
        )
        with self.assertRaises(LexicalEventError):
            self.store.load(event_id)

    def test_concurrent_identical_event_writes_are_idempotent(self):
        data = {
            "proposal_id": "p-concurrent",
            "proposer_id": "alice",
            "lemma": "term",
            "language": "en",
            "sense_id": "s-concurrent",
            "gloss": "shared test definition",
        }
        with ThreadPoolExecutor(max_workers=8) as executor:
            event_ids = list(executor.map(
                lambda _: self.store.record("proposal", "alice", data),
                range(32),
            ))
        self.assertEqual(len(set(event_ids)), 1)
        self.assertEqual(self.store.load(event_ids[0])["event_type"], "proposal")

    def test_cross_process_identical_event_writes_converge(self):
        data = {
            "proposal_id": "p-process",
            "proposer_id": "alice",
            "lemma": "term",
            "language": "en",
            "sense_id": "s-process",
            "gloss": "cross-process test definition",
        }
        with ProcessPoolExecutor(max_workers=4) as executor:
            event_ids = list(executor.map(
                _record_event_in_process,
                [self.temporary.name] * 8,
                [data] * 8,
            ))
        self.assertEqual(len(set(event_ids)), 1)
        self.assertEqual(self.store.load(event_ids[0])["event_type"], "proposal")

    def test_interrupted_event_write_cleans_temporary_file(self):
        data = {
            "proposal_id": "p-interrupted",
            "proposer_id": "alice",
            "lemma": "term",
            "language": "en",
            "sense_id": "s-interrupted",
            "gloss": "interrupted write test",
        }
        with patch("noema.events.os.replace", side_effect=OSError("simulated interruption")):
            with self.assertRaises(OSError):
                self.store.record("proposal", "alice", data)
        self.assertFalse(list(Path(self.temporary.name).glob(".noema-event-*.tmp")))
        event_id = self.store.record("proposal", "alice", data)
        self.assertEqual(self.store.load(event_id)["event_type"], "proposal")

    def test_seeded_malformed_event_records_never_leak_host_exceptions(self):
        generator = random.Random(20261212)
        values = [None, [], {}, 0, 1, True, "text", {"id": []}]
        for index in range(250):
            payload = {
                "schema_version": generator.choice([1, True, 0, "1"]),
                "event_type": generator.choice(["proposal", "adoption", "withdrawal", [], None, 1]),
                "actor_id": generator.choice(["alice", [], None, 1]),
                "data": generator.choice(values),
                "parent_event_ids": generator.choice([[], ["bad"], [None], [[], "x"]]),
            }
            canonical = json.dumps(
                payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ).encode("utf-8")
            event_id = hashlib.sha256(canonical).hexdigest()
            record = {"event_id": event_id, **payload}
            path = Path(self.temporary.name) / f"{event_id}.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            try:
                self.store.load(event_id)
            except LexicalEventError:
                continue
            except Exception as exc:
                self.fail(f"event fuzz case {index} leaked {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    unittest.main()
