"""Tests for Run 002 raw-response capture validation."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from run002_capture import PROMPT_VERSION, TRIALS_PROFILE, validate_capture


class Run002CaptureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.packets = self.root / "packets.jsonl"
        self.metadata = self.root / "metadata.json"
        self.responses = self.root / "responses.jsonl"
        packet_rows = [
            {"trial_id": f"R2T{i:05d}", "instruction": "instruction", "message": f"message {i}"}
            for i in range(1, 4)
        ]
        self.packets.write_text(
            "".join(json.dumps(row) + "\n" for row in packet_rows), encoding="utf-8"
        )
        packet_bytes = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for row in packet_rows).encode("utf-8")
        instruction_sha256 = hashlib.sha256(b"instruction").hexdigest()
        self.meta = {
            "profile": TRIALS_PROFILE,
            "trial_count": 3,
            "instruction_sha256": instruction_sha256,
            "packet_set_sha256": hashlib.sha256(packet_bytes).hexdigest(),
        }
        self.metadata.write_text(json.dumps(self.meta), encoding="utf-8")
        self.rows = [self.row(i) for i in range(1, 4)]
        self.write_rows(self.rows)

    def tearDown(self):
        self.temp.cleanup()

    def row(self, index):
        packet = {"trial_id": f"R2T{index:05d}", "instruction": "instruction", "message": f"message {index}"}
        packet_sha256 = hashlib.sha256(json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        return {
            "trial_id": f"R2T{index:05d}",
            "model_id": "provider/model-as-displayed",
            "model_version": None,
            "prompt_version": PROMPT_VERSION,
            "prompt_sha256": self.meta["instruction_sha256"],
            "packet_sha256": packet_sha256,
            "decoding": {"interface": "web_ui", "settings_exposed": False},
            "timestamp_utc": "2026-12-17T17:00:00Z",
            "raw_output": '{"profile":"example"}',
        }

    def write_rows(self, rows):
        self.responses.write_text(
            "".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows),
            encoding="utf-8",
        )

    def test_complete_capture_validates_and_hashes_original_bytes(self):
        before = self.responses.read_bytes()
        result = validate_capture(self.packets, self.metadata, self.responses)
        self.assertTrue(result["valid"])
        self.assertTrue(result["complete"])
        self.assertEqual(result["captured_trials"], 3)
        self.assertEqual(result["missing_trials"], [])
        self.assertEqual(result["packet_set_sha256"], self.meta["packet_set_sha256"])
        self.assertEqual(result["raw_response_sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(self.responses.read_bytes(), before)
        self.assertFalse(result["scoring_performed"])

    def test_packet_set_hash_rejects_modified_message_even_when_trial_ids_match(self):
        packet_rows = [json.loads(line) for line in self.packets.read_text(encoding="utf-8").splitlines()]
        packet_rows[0]["message"] = "silently substituted message"
        self.packets.write_text("".join(json.dumps(row) + "\n" for row in packet_rows), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "packet set hash"):
            validate_capture(self.packets, self.metadata, self.responses)

    def test_instruction_hash_must_match_packet_contents(self):
        metadata = dict(self.meta)
        metadata["instruction_sha256"] = "b" * 64
        self.metadata.write_text(json.dumps(metadata), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "instruction hash"):
            validate_capture(self.packets, self.metadata, self.responses)

    def test_per_trial_packet_hash_must_match(self):
        rows = list(self.rows)
        rows[0]["packet_sha256"] = "0" * 64
        self.write_rows(rows)
        with self.assertRaisesRegex(ValueError, "packet_sha256"):
            validate_capture(self.packets, self.metadata, self.responses)

    def test_partial_capture_requires_explicit_flag(self):
        self.write_rows(self.rows[:2])
        with self.assertRaisesRegex(ValueError, "incomplete"):
            validate_capture(self.packets, self.metadata, self.responses)
        result = validate_capture(
            self.packets, self.metadata, self.responses, allow_partial=True
        )
        self.assertFalse(result["complete"])
        self.assertEqual(result["missing_trials"], ["R2T00003"])

    def test_duplicate_trial_id_rejected(self):
        self.write_rows([self.rows[0], self.rows[0]])
        with self.assertRaisesRegex(ValueError, "duplicate trial_id"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )

    def test_unknown_trial_id_rejected(self):
        row = self.row(1)
        row["trial_id"] = "R2T99999"
        self.write_rows([row])
        with self.assertRaisesRegex(ValueError, "unknown trial_id"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )

    def test_instruction_0_1_prompt_version_is_rejected(self):
        row = self.row(1)
        row["prompt_version"] = "NOEMA-RUN-002-INSTRUCTION/0.1"
        self.write_rows([row])
        with self.assertRaisesRegex(ValueError, "unexpected prompt_version"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )

    def test_prompt_hash_must_match_metadata(self):
        row = self.row(1)
        row["prompt_sha256"] = "b" * 64
        self.write_rows([row])
        with self.assertRaisesRegex(ValueError, "does not match"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )

    def test_model_id_must_be_consistent_within_file(self):
        rows = [self.row(1), self.row(2)]
        rows[1]["model_id"] = "another/model"
        self.write_rows(rows)
        with self.assertRaisesRegex(ValueError, "consistent model_id"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )

    def test_duplicate_response_model_version_rejected(self):
        raw = self.responses.read_text().replace('"model_version":null',
                                                  '"model_version":"v1","model_version":null', 1)
        self.responses.write_text(raw)
        with self.assertRaisesRegex(ValueError, "duplicate JSON member"):
            validate_capture(self.packets, self.metadata, self.responses)

    def test_duplicate_packet_and_metadata_fields_rejected(self):
        before = self.packets.read_text()
        self.packets.write_text('{"trial_id":"wrong",' + before[1:])
        with self.assertRaisesRegex(ValueError, "duplicate JSON member"):
            validate_capture(self.packets, self.metadata, self.responses)
        self.packets.write_text(before)
        meta = self.metadata.read_text()
        self.metadata.write_text('{"profile":"fake",' + meta[1:])
        with self.assertRaisesRegex(ValueError, "duplicate JSON member"):
            validate_capture(self.packets, self.metadata, self.responses)

    def test_mixed_model_versions_rejected(self):
        rows = [self.row(1), self.row(2)]
        rows[0]["model_version"] = "observed-v1"
        rows[1]["model_version"] = "observed-v2"
        self.write_rows(rows)
        with self.assertRaisesRegex(ValueError, "consistent model_version"):
            validate_capture(self.packets, self.metadata, self.responses, allow_partial=True)

    def test_unknown_and_observed_model_versions_not_pooled(self):
        rows = [self.row(1), self.row(2)]
        rows[1]["model_version"] = "observed-v1"
        self.write_rows(rows)
        with self.assertRaisesRegex(ValueError, "consistent model_version"):
            validate_capture(self.packets, self.metadata, self.responses, allow_partial=True)

    def test_mixed_decoding_conditions_rejected(self):
        rows = [self.row(1), self.row(2)]
        rows[1]["decoding"]["effort"] = "high"
        self.write_rows(rows)
        with self.assertRaisesRegex(ValueError, "consistent decoding"):
            validate_capture(self.packets, self.metadata, self.responses, allow_partial=True)

    def test_order_independent_decoding_and_observed_version_preserved(self):
        rows = [self.row(1), self.row(2), self.row(3)]
        for row in rows:
            row["model_version"] = "observed-v1"
        rows[1]["decoding"] = dict(reversed(list(rows[1]["decoding"].items())))
        self.write_rows(rows)
        result = validate_capture(self.packets, self.metadata, self.responses)
        self.assertEqual(result["execution_conditions"], {
            "model_version": "observed-v1", "decoding": rows[0]["decoding"]})

    def test_nonfinite_decoding_metadata_rejected(self):
        rows = [self.row(1), self.row(2)]
        for row in rows:
            row["decoding"]["temperature"] = float("nan")
        self.write_rows(rows)
        with self.assertRaisesRegex(ValueError, "non-standard JSON constant"):
            validate_capture(self.packets, self.metadata, self.responses, allow_partial=True)

    def test_timestamp_must_explicitly_be_utc(self):
        row = self.row(1)
        row["timestamp_utc"] = "2026-12-17T19:00:00+02:00"
        self.write_rows([row])
        with self.assertRaisesRegex(ValueError, "must explicitly use UTC"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )

    def test_timestamp_without_timezone_rejected(self):
        row = self.row(1)
        row["timestamp_utc"] = "2026-12-17T17:00:00"
        self.write_rows([row])
        with self.assertRaisesRegex(ValueError, "must explicitly use UTC"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )

    def test_missing_and_extra_fields_rejected(self):
        row = self.row(1)
        del row["raw_output"]
        self.write_rows([row])
        with self.assertRaisesRegex(ValueError, "missing fields"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )
        row = self.row(1)
        row["chain_of_thought"] = "not allowed"
        self.write_rows([row])
        with self.assertRaisesRegex(ValueError, "unsupported fields"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )

    def test_response_file_must_not_be_empty(self):
        self.responses.write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "at least one row"):
            validate_capture(self.packets, self.metadata, self.responses)

    def test_model_version_may_be_null_but_not_empty(self):
        row = self.row(1)
        row["model_version"] = ""
        self.write_rows([row])
        with self.assertRaisesRegex(ValueError, "model_version"):
            validate_capture(
                self.packets, self.metadata, self.responses, allow_partial=True
            )


if __name__ == "__main__":
    unittest.main()
