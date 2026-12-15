import unittest

from tools.noema_sx02_context import ContextIntegrityError, validate_context_registry
from tools.noema_sx02_validate import parse, validate


def registry():
    return {
        "schema": "NOEMA-CONTEXT/0.1",
        "context": "n001",
        "items": {
            "#i": {
                "author": "a",
                "source_context": "n001",
                "source_act": "a1",
                "version": "v1",
            }
        },
        "acts": {
            "a1": {
                "speaker": "a",
                "operation": "ASSERT",
                "record": [
                    ["speaker", "a"], ["op", "ASSERT"], ["item", "#i"],
                    ["author", "a"], ["body", ["pred", "claim"]],
                ],
            },
            "b1": {
                "speaker": "b",
                "operation": "REPORT",
                "record": [
                    ["speaker", "b"], ["op", "REPORT"], ["item", "#i"],
                    ["author", "a"], ["reporter", "b"],
                ],
            },
        },
        "commitments": {"a": ["#i"], "b": []},
        "events": [
            {"seq": 1, "kind": "create", "item": "#i", "version": "v1",
             "actor": "a", "source_act": "a1"},
            {"seq": 2, "kind": "revise", "item": "#i", "version": "v2",
             "previous": "v1", "actor": "b", "source_act": "b1"},
            {"seq": 3, "kind": "conflict", "item": "#i", "actor": "b",
             "source_act": "b1", "alternatives": [
                 {"version": "v1", "source_act": "a1"},
                 {"version": "v2", "source_act": "b1"},
             ]},
            {"seq": 4, "kind": "retract", "item": "#i", "version": "v2",
             "actor": "b", "source_act": "b1"},
        ],
    }


class ContextIntegrityTests(unittest.TestCase):
    def test_valid_append_only_history_preserves_revision_conflict_and_retraction(self):
        self.assertEqual(
            validate_context_registry(registry(), "n001", ["a", "b"]),
            "versioned_append_only",
        )

    def test_legacy_registry_is_explicitly_unverified(self):
        self.assertEqual(
            validate_context_registry(
                {"context": "n001", "items": {"#i": "a"}, "acts": {}, "commitments": {}},
                "n001", ["a", "b"],
            ),
            "legacy_unverified",
        )

    def test_revision_cannot_overwrite_unknown_or_unlinked_version(self):
        data = registry()
        data["events"][1]["previous"] = "missing"
        with self.assertRaisesRegex(ContextIntegrityError, "known prior version"):
            validate_context_registry(data, "n001", ["a", "b"])

    def test_conflict_requires_all_alternatives_to_be_preserved(self):
        data = registry()
        data["events"][2]["alternatives"] = [{"version": "v2", "source_act": "b1"}]
        with self.assertRaisesRegex(ContextIntegrityError, "at least two alternatives"):
            validate_context_registry(data, "n001", ["a", "b"])

    def test_history_sequence_cannot_be_reordered_or_overwritten(self):
        data = registry()
        data["events"][2]["seq"] = 9
        with self.assertRaisesRegex(ContextIntegrityError, "contiguous"):
            validate_context_registry(data, "n001", ["a", "b"])

    def test_imported_item_source_provenance_is_checked(self):
        data = registry()
        data["items"]["#i"]["source_act"] = "b1"
        with self.assertRaisesRegex(ContextIntegrityError, "source act provenance"):
            validate_context_registry(data, "n001", ["a", "b"])

    def test_local_commitments_cannot_reference_unknown_items(self):
        data = registry()
        data["commitments"]["b"] = ["#missing"]
        with self.assertRaisesRegex(ContextIntegrityError, "unknown item"):
            validate_context_registry(data, "n001", ["a", "b"])

    def test_versioned_registry_imports_item_through_frame_validator(self):
        frame = parse("""
        (frame (profile NOEMA-SX/0.2) (context n001) (message m2)
          (participants a b) (lexicon l1)
          (acts
            (act report2 (speaker b) (op REPORT) (item #i) (author a)
              (reporter b) (endorse no) (verify unverified))))
        """)
        data = registry()
        data["events"] = data["events"][:1]
        data["commitments"] = {"a": ["#i"], "b": []}
        result = validate(frame, context_registry=data)
        self.assertEqual(result["context_integrity"], "versioned_append_only")
        self.assertEqual(result["items_defined"], 0)


if __name__ == "__main__":
    unittest.main()
