"""Independent correction-target controls and backward-behavior checks."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).parent
OLD = HERE.parent / 'task-role-contract-01'
import task_role_contract as contract


def run_case(case):
    return contract.check_append(**case['input'])


class RoleContractV2Tests(unittest.TestCase):
    def test_v1_frozen_expectations_unchanged_under_new_profile(self):
        fixture = json.loads((OLD / 'author-cases.json').read_bytes())
        self.assertEqual(len(fixture['cases']), 50)
        for original in fixture['cases']:
            with self.subTest(case=original['name']):
                case = copy.deepcopy(original)
                if case['input']['contract'].get('profile') == 'NOEMA-TASK-ROLE-CONTRACT/0.1':
                    case['input']['contract']['profile'] = contract.PROFILE
                if case['expected'] == {'exception': 'ValueError'}:
                    with self.assertRaises(ValueError):
                        run_case(case)
                else:
                    self.assertEqual(run_case(case), case['expected'])

    def test_independent_correction_fixture(self):
        fixture = json.loads((HERE / 'author-cases.json').read_bytes())
        self.assertEqual(hashlib.sha256((HERE / 'SPECIFICATION.md').read_bytes()).hexdigest(),
                         '2653bdabca5477f5cc993311f813a456901d19ff75eedd72ab46faff2c42248e')
        self.assertEqual(hashlib.sha256((HERE / 'author-cases.json').read_bytes()).hexdigest(),
                         'fa7411b34154f98cc8d0aa6489a4edac31178c67bbb04b0dad870a2d77673c5c')
        self.assertEqual(len(fixture['cases']), 23)
        tally = {'accepted': 0, 'contract_refused': 0, 'structural_refused': 0, 'stale': 0, 'malformed': 0}
        for case in fixture['cases']:
            with self.subTest(case=case['name']):
                if case['expected'] == {'exception': 'ValueError'}:
                    with self.assertRaises(ValueError):
                        run_case(case)
                    tally['malformed'] += 1
                else:
                    got = run_case(case)
                    self.assertEqual(got, case['expected'])
                    if got['contract_valid']:
                        tally['accepted'] += 1
                    elif got['prior_binding_match'] is False:
                        tally['stale'] += 1
                    elif not got['structural_valid']:
                        tally['structural_refused'] += 1
                    else:
                        tally['contract_refused'] += 1
        self.assertEqual(tally, {'accepted': 2, 'contract_refused': 8, 'structural_refused': 5,
                                 'stale': 1, 'malformed': 7})

    def test_wrong_target_is_structurally_valid_but_changes_history(self):
        fixture = json.loads((HERE / 'author-cases.json').read_bytes())
        cases = {case['name']: case for case in fixture['cases']}
        correct = cases['baseline_exact_old_claim']['input']
        crossed = cases['crossed_prior_claim']['input']
        self.assertEqual(correct['prior'], crossed['prior'])
        states = [contract.discourse.inspect_transcript(x['prior'] + '\n' + x['append'])
                  for x in (correct, crossed)]
        self.assertEqual(states[0]['claim_states'], {'c1': 'superseded', 'c2': 'active', 'c3': 'active'})
        self.assertEqual(states[1]['claim_states'], {'c1': 'active', 'c2': 'superseded', 'c3': 'active'})
        self.assertEqual(states[0]['successors'], {'c1': 'c3'})
        self.assertEqual(states[1]['successors'], {'c2': 'c3'})
        original_contract = copy.deepcopy(correct['contract'])
        original_contract['profile'] = contract.base.PROFILE
        with self.assertRaises(ValueError):
            contract.base.check_append(correct['prior'], correct['append'], original_contract)

    def test_cli_matches_all_independent_cases(self):
        fixture = json.loads((HERE / 'author-cases.json').read_bytes())
        for case in fixture['cases']:
            with self.subTest(case=case['name']):
                q = subprocess.run([sys.executable, str(HERE / 'task_role_contract.py')],
                                   input=json.dumps(case['input']).encode(),
                                   capture_output=True, timeout=5)
                if case['expected'] == {'exception': 'ValueError'}:
                    self.assertEqual((q.returncode, q.stdout), (2, b''))
                    self.assertTrue(q.stderr)
                else:
                    self.assertEqual(q.returncode, 0 if case['expected']['contract_valid'] else 2)
                    self.assertEqual(json.loads(q.stdout), case['expected'])
                    self.assertEqual(q.stderr, b'')

    def test_invalid_cli_json_refused(self):
        for raw in (b'{"prior":"x","prior":"y","append":"z","contract":{}}', b'not-json'):
            q = subprocess.run([sys.executable, str(HERE / 'task_role_contract.py')],
                               input=raw, capture_output=True, timeout=5)
            self.assertEqual((q.returncode, q.stdout), (2, b''))
            self.assertTrue(q.stderr)


if __name__ == '__main__':
    unittest.main()
