"""Synthetic and fixture-only checks for the masked Run 002 candidate."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from tools.noema_sx02_validate import parse, validate
from run002_batch_score import score_capture
from run002_capture import PROMPT_VERSION, validate_capture
from run002_masked import ROOT, check_labels, masked_trials, packet_bytes, write_candidate
from run002_trials import _json_text, build_trials

GOLD = ROOT / "gold-targets-0.1.json"
HASH = "f225645c8d962d47f1e873c1fa604d2fbd83d9e52d96eb14627fbbf352cfcb92"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class MaskedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.old_key, _ = build_trials(
            read(ROOT / "representations-0.1.json"), read(GOLD), ROOT, seed=20261217)
        cls.new, cls.key, cls.meta = masked_trials()
        cls.labels = {k["case_id"] for k in cls.key}

    def test_detects_historical_headers(self):
        found = [p for p in self.old if any(f"(message {c})" in p["message"] for c in self.labels)]
        self.assertEqual(len(found), 10)
        with self.assertRaisesRegex(ValueError, "case label"):
            check_labels(self.old, self.labels)

    def test_no_case_names_in_payloads(self):
        check_labels(self.new, self.labels)
        for packet in self.new:
            for label in self.labels:
                self.assertNotIn(label, _json_text(packet))

    def test_rejects_reintroduction_or_extra_fields(self):
        for change in ({"instruction": "see A1"}, {"message": '{"ref":"D2"}'},
                       {"message": "(message B2)"}, {"case_id": "hidden"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_labels([dict(self.new[0], **change)], self.labels)

    def test_only_header_and_trial_id_change(self):
        lexicon = read(ROOT / "run002_experimental_lexicon.json")
        for before, after, old_key, key in zip(self.old, self.new, self.old_key, self.key, strict=True):
            tid = after["trial_id"]
            self.assertEqual(key, dict(old_key, trial_id=tid))
            self.assertEqual(before["instruction"], after["instruction"])
            if key["representation"] == "noema_sx_0_2":
                tree = parse(after["message"])
                self.assertEqual(validate(tree, lexicon_registry=lexicon)["message"], tid)
                restored = after["message"].replace(f"(message {tid})", f"(message {key['case_id']})")
                self.assertEqual(restored, before["message"])
            else:
                self.assertEqual(after["message"], before["message"])

    def test_fingerprints_and_namespaces(self):
        self.assertEqual(len({p["trial_id"] for p in self.new}), 30)
        self.assertTrue({p["trial_id"] for p in self.old}.isdisjoint(p["trial_id"] for p in self.new))
        self.assertEqual(sha256(packet_bytes(self.new)).hexdigest(), HASH)
        self.assertEqual(self.meta["packet_set_sha256"], HASH)

    def test_separation_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "candidate"
            write_candidate(out)
            self.assertEqual({p.name for p in (out / "operator").iterdir()},
                             {"decoder_packets.jsonl", "trial_metadata.json"})
            self.assertEqual(read(out / "private/answer_key.json")["trials"], self.key)
            with self.assertRaises(FileExistsError):
                write_candidate(out)

    def test_capture_and_scoring_integration(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "candidate"
            write_candidate(out)
            packets = out / "operator/decoder_packets.jsonl"
            metadata = out / "operator/trial_metadata.json"
            responses = out / "synthetic.jsonl"
            rows = [dict(trial_id=p["trial_id"], model_id="synthetic", model_version=None,
                         prompt_version=PROMPT_VERSION, prompt_sha256=self.meta["instruction_sha256"],
                         packet_sha256=sha256(_json_text(p).encode()).hexdigest(), decoding={},
                         timestamp_utc="2000-01-01T00:00:00Z", raw_output="synthetic refusal")
                    for p in self.new]
            responses.write_bytes(packet_bytes(rows))
            report = score_capture(packets, metadata, out / "private/answer_key.json", GOLD, responses)
            self.assertTrue(report["capture_complete"])
            self.assertEqual([x["status"] for x in report["trial_results"]], ["malformed_json"] * 30)
            answer = out / "private/answer_key.json"
            changed = read(answer)
            first = changed["trials"][0]
            second = next(row for row in changed["trials"] if row["case_id"] == first["case_id"]
                          and row["representation"] != first["representation"])
            first["representation"], second["representation"] = second["representation"], first["representation"]
            answer.write_text(_json_text(changed))
            with self.assertRaisesRegex(ValueError, "trial mapping"):
                score_capture(packets, metadata, answer, GOLD, responses)
            rows[0]["trial_id"] = self.old[0]["trial_id"]
            responses.write_bytes(packet_bytes(rows))
            with self.assertRaisesRegex(ValueError, "unknown trial_id"):
                validate_capture(packets, metadata, responses)
