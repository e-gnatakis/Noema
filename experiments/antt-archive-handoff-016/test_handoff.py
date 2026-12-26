"""Actual pinned-source semantic gate and carrier parity regression tests."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
import handoff
import run_cases

HERE = Path(__file__).parent
RESULT_SHA = '9920f212979399842ba5cc73da8f322d0e18e2f9d45c2207551525bb32282684'


class Handoff016Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.task = handoff.load_task()
        source_dir = os.environ.get('NOEMA_016_SOURCE_DIR')
        if not source_dir:
            raise RuntimeError('NOEMA_016_SOURCE_DIR must contain the three exact pinned public source bodies e1,e2,e3')
        cls.paths = {k: Path(source_dir) / k for k in ('e1', 'e2', 'e3')}
        cls.bodies = {k: p.read_bytes() for k, p in cls.paths.items()}
        cls.fixture_raw = (HERE / 'author-cases.json').read_bytes()
        cls.fixture = handoff.strict_json(cls.fixture_raw)
        cls.cases = {c['id']: c for c in cls.fixture['cases']}

    def test_exact_independent_all_arm_report_replay(self):
        actual = run_cases.run(self.task, self.bodies, self.fixture_raw)
        replay = (json.dumps(actual, indent=2, ensure_ascii=False) + '\n').encode()
        raw = (HERE / 'results.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), RESULT_SHA)
        self.assertEqual(replay, raw)
        self.assertTrue(actual['all_three_complete_results_equal'])
        self.assertEqual(actual['metrics_per_carrier']['structural_only_wrong_candidate_exports_prevented'], 11)

    def test_literal_archive_pin_is_not_optional(self):
        append = self.cases['baseline']['append']
        bad = {**self.bodies, 'e3': self.bodies['e3'] + b' '}
        for arm in handoff.ARMS:
            payload = handoff.render_arm(arm, append)
            for bodies in (bad, {'e1': self.bodies['e1'], 'e2': self.bodies['e2']}):
                with self.subTest(arm=arm):
                    r = handoff.evaluate(arm, payload, self.task, bodies)
                    self.assertEqual(r['stage'], 'SOURCE_UNAVAILABLE')
                    self.assertTrue(r['role_result']['contract_valid'])
                    self.assertIsNone(r['export'])
                    self.assertIsNotNone(r['structural_only_export'])

    def test_independent_archived_polarity_gate_catches_role_valid_case(self):
        payload = self.cases['false-negative-independent-check']['append']
        for arm in handoff.ARMS:
            r = handoff.evaluate(arm, handoff.render_arm(arm, payload), self.task, self.bodies)
            self.assertEqual(r['stage'], 'ARCHIVE_REFUSED')
            self.assertTrue(r['role_result']['contract_valid'])
            self.assertTrue(r['archive_checked'])
            self.assertEqual(r['archive_errors'], self.cases['false-negative-independent-check']['expected']['errors'])
            self.assertIsNone(r['export'])
            self.assertFalse(r['scientific_truth_established'])

    def test_targeted_correction_and_explicit_repair(self):
        for arm in handoff.ARMS:
            old = handoff.evaluate(arm, handoff.render_arm(arm, self.cases['wrong-prior-target']['append']), self.task, self.bodies)
            fixed = handoff.evaluate(arm, handoff.render_arm(arm, self.cases['explicit-corrected-resubmission']['append']), self.task, self.bodies)
            self.assertEqual(old['stage'], 'ROLE_REFUSED')
            self.assertIsNone(old['export'])
            self.assertEqual(old['structural_only_export']['successors'], {'c2': 'c3'})
            self.assertEqual(fixed['stage'], 'ACCEPTED')
            self.assertEqual(fixed['export']['successors'], {'c1': 'c3'})
            self.assertFalse(fixed['export']['canonical_promotion_authorized'])

    def test_carrier_specific_malformed_controls_not_in_common_tally(self):
        payloads = {'native': '(broken', 'json': '[{"type":"scope","type":"source"}]', 'english': 'unrecognized prose'}
        for arm, raw in payloads.items():
            r = handoff.evaluate(arm, raw, self.task, self.bodies)
            self.assertEqual(r['stage'], 'STRUCTURAL_INVALID')
            self.assertIsNone(r['structural_only_export'])
            self.assertIsNone(r['export'])

    def test_actual_cli_acceptance_and_refusal_all_carriers(self):
        cli = [sys.executable, str(HERE / 'handoff.py')]
        for k, path in self.paths.items():
            cli += ['--' + k, str(path)]
        for arm in handoff.ARMS:
            for case, exit_code in (('baseline', 0), ('wrong-prior-target', 2)):
                with self.subTest(arm=arm, case=case):
                    payload = handoff.render_arm(arm, self.cases[case]['append'])
                    q = subprocess.run(cli + ['--arm', arm], input=payload.encode(), capture_output=True, timeout=5)
                    self.assertEqual(q.returncode, exit_code)
                    self.assertEqual(q.stderr, b'')
                    self.assertEqual(json.loads(q.stdout), handoff.evaluate(arm, payload, self.task, self.bodies))


if __name__ == '__main__':
    unittest.main()
