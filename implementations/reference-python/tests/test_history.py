import hashlib
import json
import random
import tempfile
import unittest
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from unittest.mock import patch
from pathlib import Path

from noema.history import LexiconHistoryError, LexiconRevisionStore
from noema.semantics import (
    LexicalEntry, Lexicon, LexiconScope, Provenance, SemanticContext, Sense,
    interpret,
)


def make_lexicon(
    lexicon_id="lex-a",
    owner_id="participant-a",
    revision=1,
    gloss="visible radiation",
    *,
    parent_revision=None,
    forked_from_lexicon_id=None,
    forked_from_revision=None,
):
    sense = Sense(
        "sense-a", gloss, Provenance("test-fixture", owner_id)
    )
    entry = LexicalEntry("entry-a", "φως", "el", (sense,))
    return Lexicon(
        lexicon_id,
        owner_id,
        LexiconScope.PRIVATE,
        revision,
        (entry,),
        parent_revision=parent_revision,
        forked_from_lexicon_id=forked_from_lexicon_id,
        forked_from_revision=forked_from_revision,
    )


def _save_snapshot_in_process(directory, lexicon):
    return LexiconRevisionStore(directory).save(lexicon)


class LexiconRevisionStoreTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.store = LexiconRevisionStore(self.temporary.name)

    def test_save_is_deterministic_and_load_restores_exact_snapshot(self):
        original = make_lexicon()
        revision_id = self.store.save(original)
        self.assertEqual(self.store.save(original), revision_id)

        restored = self.store.load(revision_id)
        self.assertEqual(restored.id, original.id)
        self.assertEqual(restored.owner_id, original.owner_id)
        self.assertEqual(restored.revision, original.revision)
        self.assertEqual(restored.entries, original.entries)
        self.assertEqual(restored.revision_id, revision_id)

    def test_interpretation_candidate_retains_content_revision_id(self):
        revision_id = self.store.save(make_lexicon())
        restored = self.store.load(revision_id)
        context = SemanticContext("ctx-history", "observer", (restored.id,))
        result = interpret("φως", context, (restored,))
        candidate = result.resolve("sense-a")
        self.assertEqual(candidate.revision_id, revision_id)
        self.assertEqual(candidate.lexicon_revision, 1)

    def test_same_local_revision_in_different_lexicons_has_distinct_identity(self):
        first = self.store.save(make_lexicon("lex-a", "alice", 1, "radiation"))
        second = self.store.save(make_lexicon("lex-b", "bob", 1, "insight"))
        self.assertNotEqual(first, second)
        self.assertEqual(self.store.load(first).revision, self.store.load(second).revision)

    def test_same_lexicon_revision_requires_exact_stored_parent(self):
        first = self.store.save(make_lexicon())
        child = make_lexicon(revision=2, gloss="visible radiation and light", parent_revision=1)
        child_id = self.store.save(child, parent_revision_ids=(first,))
        self.assertEqual(self.store.parents(child_id), (first,))
        self.assertEqual(self.store.verify_history(child_id), (first, child_id))

    def test_fork_requires_exact_source_snapshot(self):
        source = self.store.save(make_lexicon("lex-source", "source", 4, "light"))
        fork = make_lexicon(
            "lex-fork", "fork-owner", 1, "insight",
            forked_from_lexicon_id="lex-source",
            forked_from_revision=4,
        )
        fork_id = self.store.save(fork, parent_revision_ids=(source,))
        self.assertEqual(self.store.parents(fork_id), (source,))
        self.assertEqual(self.store.load(fork_id).forked_from_lexicon_id, "lex-source")

    def test_fork_cannot_claim_a_missing_or_wrong_source_revision(self):
        source = self.store.save(make_lexicon("lex-source", "source", 4, "light"))
        fork = make_lexicon(
            "lex-fork", "fork-owner", 1, "insight",
            forked_from_lexicon_id="lex-source",
            forked_from_revision=3,
        )
        with self.assertRaises(LexiconHistoryError):
            self.store.save(fork, parent_revision_ids=(source,))

    def test_missing_parent_is_rejected(self):
        child = make_lexicon(revision=2, parent_revision=1)
        with self.assertRaises(LexiconHistoryError):
            self.store.save(child)

    def test_modified_snapshot_is_detected(self):
        revision_id = self.store.save(make_lexicon())
        path = Path(self.temporary.name) / f"{revision_id}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        record["payload"]["lexicon"]["entries"][0]["lemma"] = "altered"
        path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(LexiconHistoryError):
            self.store.load(revision_id)

    def test_missing_parent_file_is_detected(self):
        parent = self.store.save(make_lexicon())
        child = make_lexicon(revision=2, parent_revision=1)
        child_id = self.store.save(child, parent_revision_ids=(parent,))
        (Path(self.temporary.name) / f"{parent}.json").unlink()
        with self.assertRaises(LexiconHistoryError):
            self.store.load(child_id)

    def test_non_object_record_is_rejected_cleanly(self):
        revision_id = self.store.save(make_lexicon())
        path = Path(self.temporary.name) / f"{revision_id}.json"
        path.write_text("[]", encoding="utf-8")
        with self.assertRaises(LexiconHistoryError):
            self.store.load(revision_id)

    def test_non_string_parent_reference_is_rejected_cleanly(self):
        revision_id = self.store.save(make_lexicon())
        path = Path(self.temporary.name) / f"{revision_id}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        record["payload"]["parent_revision_ids"] = [[]]
        path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(LexiconHistoryError):
            self.store.load(revision_id)

    def test_invalid_revision_id_is_rejected(self):
        with self.assertRaises(LexiconHistoryError):
            self.store.load("../../outside")

    def test_non_string_parent_id_is_rejected_as_history_error(self):
        with self.assertRaises(LexiconHistoryError):
            self.store.save(make_lexicon(), parent_revision_ids=([],))

    def test_unhashed_record_metadata_is_rejected(self):
        revision_id = self.store.save(make_lexicon())
        path = Path(self.temporary.name) / f"{revision_id}.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        record["unhashed_metadata"] = "not covered by the digest"
        path.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(LexiconHistoryError):
            self.store.load(revision_id)

    def test_oversized_snapshot_is_rejected_before_write(self):
        with self.assertRaises(LexiconHistoryError):
            self.store.save(make_lexicon(gloss="x" * 1_000_001))

    def test_oversized_existing_record_is_rejected_before_read(self):
        revision_id = self.store.save(make_lexicon())
        path = Path(self.temporary.name) / f"{revision_id}.json"
        path.write_bytes(path.read_bytes() + b" " * 1_000_001)
        with self.assertRaises(LexiconHistoryError):
            self.store.load(revision_id)

    def test_symlinked_snapshot_record_is_rejected(self):
        revision_id = self.store.save(make_lexicon())
        path = Path(self.temporary.name) / f"{revision_id}.json"
        outside = Path(self.temporary.name) / "outside-record.json"
        path.replace(outside)
        path.symlink_to(outside)
        with self.assertRaises(LexiconHistoryError):
            self.store.load(revision_id)

    def test_idempotent_save_bounds_reads_of_existing_records(self):
        lexicon = make_lexicon()
        revision_id = self.store.save(lexicon)
        path = Path(self.temporary.name) / f"{revision_id}.json"
        path.write_bytes(b"x" * 1_000_001)
        with self.assertRaises(LexiconHistoryError):
            self.store.save(lexicon)

    def test_excessive_parent_generator_is_bounded(self):
        with self.assertRaises(LexiconHistoryError):
            self.store.save(
                make_lexicon(),
                parent_revision_ids=(str(index) for index in range(10_000_000)),
            )

    def test_deeply_nested_json_is_reported_as_corrupt(self):
        revision_id = self.store.save(make_lexicon())
        path = Path(self.temporary.name) / f"{revision_id}.json"
        path.write_text('{"x":' * 1_200 + "0" + "}" * 1_200, encoding="utf-8")
        with self.assertRaises(LexiconHistoryError):
            self.store.load(revision_id)

    def test_history_verification_handles_more_than_recursion_limit(self):
        parent_id = None
        total = 1_050
        for revision in range(1, total + 1):
            lexicon = make_lexicon(
                revision=revision,
                parent_revision=revision - 1 if revision > 1 else None,
            )
            parent_ids = (parent_id,) if parent_id is not None else ()
            parent_id = self.store.save(lexicon, parent_revision_ids=parent_ids)
        history = self.store.verify_history(parent_id)
        self.assertEqual(len(history), total)
        self.assertEqual(history[0], self.store.parents(history[1])[0])
        self.assertEqual(history[-1], parent_id)

    def test_parent_reference_limit_is_enforced(self):
        with self.assertRaises(LexiconHistoryError):
            self.store.save(
                make_lexicon(),
                parent_revision_ids=(str(index) for index in range(1_025)),
            )

    def test_save_rejects_non_lexicon_values(self):
        with self.assertRaises(LexiconHistoryError):
            self.store.save("not-a-lexicon")

    def test_concurrent_identical_snapshot_writes_are_idempotent(self):
        lexicon = make_lexicon()
        with ThreadPoolExecutor(max_workers=8) as executor:
            revision_ids = list(executor.map(lambda _: self.store.save(lexicon), range(32)))
        self.assertEqual(len(set(revision_ids)), 1)
        loaded = self.store.load(revision_ids[0])
        self.assertEqual((loaded.id, loaded.revision), (lexicon.id, lexicon.revision))

    def test_cross_process_identical_snapshot_writes_converge(self):
        lexicon = make_lexicon()
        with ProcessPoolExecutor(max_workers=4) as executor:
            revision_ids = list(executor.map(
                _save_snapshot_in_process,
                [self.temporary.name] * 8,
                [lexicon] * 8,
            ))
        self.assertEqual(len(set(revision_ids)), 1)
        self.assertEqual(self.store.load(revision_ids[0]).revision, lexicon.revision)

    def test_interrupted_snapshot_write_cleans_temporary_file(self):
        lexicon = make_lexicon()
        with patch("noema.history.os.replace", side_effect=OSError("simulated interruption")):
            with self.assertRaises(OSError):
                self.store.save(lexicon)
        self.assertFalse(list(Path(self.temporary.name).glob(".noema-revision-*.tmp")))
        self.assertEqual(self.store.save(lexicon), self.store.save(lexicon))

    def test_seeded_malformed_snapshot_records_never_leak_host_exceptions(self):
        generator = random.Random(20261211)
        values = [None, [], {}, 0, 1, True, "text", {"id": []}, {"entries": [None]}]
        for index in range(250):
            payload = {
                "schema_version": generator.choice([1, True, 0, "1"]),
                "lexicon": generator.choice(values),
                "parent_revision_ids": generator.choice([[], ["bad"], [None], [[], "x"]]),
            }
            canonical = json.dumps(
                payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ).encode("utf-8")
            revision_id = hashlib.sha256(canonical).hexdigest()
            record = {"revision_id": revision_id, "payload": payload}
            path = Path(self.temporary.name) / f"{revision_id}.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            try:
                self.store.load(revision_id)
            except LexiconHistoryError:
                continue
            except Exception as exc:
                self.fail(f"snapshot fuzz case {index} leaked {type(exc).__name__}: {exc}")

    def test_boolean_schema_version_is_rejected_even_though_true_equals_one(self):
        payload = {
            "schema_version": True,
            "lexicon": {},
            "parent_revision_ids": [],
        }
        canonical = json.dumps(
            payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        revision_id = hashlib.sha256(canonical).hexdigest()
        record = {"revision_id": revision_id, "payload": payload}
        (Path(self.temporary.name) / f"{revision_id}.json").write_text(
            json.dumps(record), encoding="utf-8"
        )
        with self.assertRaises(LexiconHistoryError):
            self.store.load(revision_id)


if __name__ == "__main__":
    unittest.main()
