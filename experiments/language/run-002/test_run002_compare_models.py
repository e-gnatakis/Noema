"""Cross-model comparison: fixtures are synthetic, raw-backed scored captures."""
import copy
from hashlib import sha256
import json
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest

from run002_compare_models import compare_reports
from run002_batch_score import score_capture
from run002_capture import PROMPT_VERSION
from run002_trials import build_trials, _json_text

ROOT = Path(__file__).parent
GOLD = ROOT / "gold-targets-0.1.json"


class Run002ModelComparisonTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        corpus = json.loads((ROOT / "representations-0.1.json").read_text())
        gold = json.loads(GOLD.read_text())
        packets, key, meta = build_trials(corpus, gold, ROOT, seed=20261217)
        self.packets = root / "packets.jsonl"
        self.metadata = root / "metadata.json"
        self.key = root / "answer.json"
        self.packets.write_text("".join(_json_text(row) + "\n" for row in packets))
        self.metadata.write_text(_json_text(meta))
        self.key.write_text(_json_text({"metadata": meta, "trials": key}))
        self.responses = []
        self.reports = []
        for model in ("synthetic/claude", "synthetic/gemini", "synthetic/grok"):
            raw = root / f"{model.split('/')[1]}.jsonl"
            rows = []
            for packet, entry in zip(packets, key, strict=True):
                if entry["case_id"] not in ("A1", "A2"):
                    continue
                if entry["representation"] == "json_compact_canonical":
                    continue
                if entry["representation"] == "noema_sx_0_2":
                    output = "test refusal" if model.endswith("claude") else "{}" if model.endswith("gemini") else _json_text(entry["gold"])
                else:
                    target = copy.deepcopy(entry["gold"])
                    if model.endswith("grok"):
                        target["records"][0]["act_id"] = "synthetic"
                    output = _json_text(target)
                rows.append(dict(trial_id=entry["trial_id"], model_id=model, model_version=None,
                                 prompt_version=PROMPT_VERSION, prompt_sha256=meta["instruction_sha256"],
                                 packet_sha256=sha256(_json_text(packet).encode()).hexdigest(),
                                 decoding={"interface":"synthetic-fixture","settings_exposed":False},
                                 timestamp_utc="2000-01-01T00:00:00Z", raw_output=output))
            raw.write_text("".join(_json_text(row) + "\n" for row in rows))
            self.responses.append(raw)
            self.reports.append(score_capture(self.packets, self.metadata, self.key,
                                              GOLD, raw, allow_partial=True))

    def compare(self, reports=None, responses=None, allow_partial=True):
        return compare_reports(self.reports if reports is None else reports,
                               packets_path=self.packets, metadata_path=self.metadata,
                               answer_key_path=self.key, frozen_gold_path=GOLD,
                               responses_paths=self.responses if responses is None else responses,
                               allow_partial=allow_partial)

    def test_comparison_recomputes_complete_mapping_and_keeps_failures_visible(self):
        result = self.compare()
        english = result["cross_model"]["controlled_english"]
        self.assertEqual(english["scored_by_every_model"], 2)
        sx = result["cross_model"]["noema_sx_0_2"]
        self.assertEqual(sx["scored_by_every_model"], 0)
        self.assertEqual(sx["partially_scored_trials"], 2)
        self.assertEqual(result["models"]["synthetic/claude"]["noema_sx_0_2"]["malformed_json"], 2)
        self.assertEqual(result["expected_trials"], 30)
        self.assertTrue(result["raw_captures_recomputed"])
        self.assertFalse(result["provider_authentication_established"])
        self.assertFalse(result["semantic_equivalence_established"])

    def test_conditions_and_raw_hashes_preserved_in_comparison(self):
        result = self.compare()
        self.assertEqual(result["execution_conditions_by_model"]["synthetic/claude"]["execution_conditions"],
                         self.reports[0]["execution_conditions"])
        self.assertEqual(result["raw_response_sha256_by_model"]["synthetic/claude"],
                         sha256(self.responses[0].read_bytes()).hexdigest())

    def test_tampered_conditions_rejected(self):
        reports = copy.deepcopy(self.reports)
        reports[1]["execution_conditions"]["decoding"]["effort"] = "high"
        with self.assertRaisesRegex(ValueError, "recomputed"):
            self.compare(reports)

    def test_old_report_requires_regeneration(self):
        reports = copy.deepcopy(self.reports)
        reports[0]["profile"] = "NOEMA-RUN-002-BATCH-SCORE/0.2"
        with self.assertRaisesRegex(ValueError, "valid Run 002 batch-score report"):
            self.compare(reports)

    def test_different_packet_set_is_rejected(self):
        reports = copy.deepcopy(self.reports)
        reports[1]["packet_set_sha256"] = "9" * 64
        with self.assertRaisesRegex(ValueError, "recomputed"):
            self.compare(reports)

    def test_renamed_model_report_is_rejected(self):
        reports = copy.deepcopy(self.reports)
        reports[0]["model_id"] = "synthetic/forged"
        with self.assertRaisesRegex(ValueError, "recomputed"):
            self.compare(reports)

    def test_all_reports_shortened_to_identical_fake_mapping_rejected(self):
        reports = copy.deepcopy(self.reports)
        for report in reports:
            row = next(row for row in report["trial_results"] if row["status"] == "scored")
            row.update(exact_match=True, precision=0, recall=0, f1=1)
            report["trial_results"] = [row]
            report["expected_trials"] = 1
        with self.assertRaisesRegex(ValueError, "recomputed"):
            self.compare(reports)

    def test_tampered_metric_rejected_even_with_mapping_intact(self):
        reports = copy.deepcopy(self.reports)
        row = next(row for row in reports[0]["trial_results"] if row["status"] == "scored")
        row["f1"] = 0.123
        with self.assertRaisesRegex(ValueError, "recomputed"):
            self.compare(reports)

    def test_duplicate_raw_capture_identity_rejected(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            self.compare([self.reports[0]] * 2, [self.responses[0]] * 2)

    def test_raw_capture_change_or_missing_path_rejected(self):
        before = self.responses[0].read_bytes()
        self.responses[0].write_bytes(before.replace(b"test refusal", b"changed refusal"))
        with self.assertRaisesRegex(ValueError, "recomputed"):
            self.compare()
        with self.assertRaisesRegex(ValueError, "one archived response"):
            self.compare(responses=self.responses[:1])

    def _cli(self, script, args):
        return subprocess.run([sys.executable, str(ROOT / script), *map(str,args)],
                              capture_output=True, text=True)

    def test_cli_output_never_overwrites_any_input_or_alias(self):
        common = ["--packets", self.packets, "--metadata", self.metadata,
                  "--answer-key", self.key, "--frozen-gold", GOLD]
        root = Path(self.temp.name)
        score_paths = [root / f"report{i}.json" for i in range(len(self.reports))]
        for path, report in zip(score_paths, self.reports):
            path.write_text(_json_text(report))
        aliases = [self.responses[0], root / "hardlink.jsonl", root / "symlink.jsonl"]
        aliases[1].hardlink_to(self.responses[0])
        aliases[2].symlink_to(self.responses[0])
        raw_before = self.responses[0].read_bytes()
        for alias in aliases:
            capture = self._cli("run002_capture.py", ["--packets", self.packets,
                  "--metadata", self.metadata, "--responses", self.responses[0],
                  "--allow-partial", "--report", alias])
            score = self._cli("run002_batch_score.py", [*common, "--responses",
                  self.responses[0], "--allow-partial", "--output", alias])
            compare = self._cli("run002_compare_models.py", [*common, "--reports",
                  *score_paths, "--responses", *self.responses, "--allow-partial", "--output", alias])
            self.assertNotEqual(capture.returncode, 0)
            self.assertNotEqual(score.returncode, 0)
            self.assertNotEqual(compare.returncode, 0)
            self.assertEqual(self.responses[0].read_bytes(), raw_before)
        before_report = score_paths[0].read_bytes()
        compare = self._cli("run002_compare_models.py", [*common, "--reports", *score_paths,
                  "--responses", *self.responses, "--allow-partial", "--output", score_paths[0]])
        self.assertNotEqual(compare.returncode, 0)
        self.assertEqual(score_paths[0].read_bytes(), before_report)
        fresh = root / "comparison.json"
        compare = self._cli("run002_compare_models.py", [*common, "--reports", *score_paths,
                  "--responses", *self.responses, "--allow-partial", "--output", fresh])
        self.assertEqual(compare.returncode, 0, compare.stderr)
        self.assertTrue(json.loads(fresh.read_text())["raw_captures_recomputed"])

    def test_cli_duplicate_score_report_rejected(self):
        root = Path(self.temp.name)
        paths = [root / f"report{i}.json" for i in range(len(self.reports))]
        for path, report in zip(paths, self.reports):
            path.write_text(_json_text(report))
        paths[0].write_text('{"model_id":"forged",' + paths[0].read_text()[1:])
        output = root / "comparison.json"
        result = self._cli("run002_compare_models.py", ["--packets",self.packets,
                           "--metadata",self.metadata,"--answer-key",self.key,"--frozen-gold",GOLD,
                           "--reports",*paths,"--responses",*self.responses,
                           "--allow-partial","--output",output])
        self.assertNotEqual(result.returncode,0)
        self.assertIn("duplicate JSON member",result.stderr)
        self.assertFalse(output.exists())

    def test_explicit_partial_permission_required(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.compare(allow_partial=False)


if __name__ == "__main__":
    unittest.main()
