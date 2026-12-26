"""Independent typed-input controls plus exact existing native comparator cases."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
import task_role_contract as contract

HERE = Path(__file__).parent
OLD = HERE.parent / 'task-role-contract-01'
ARCHIVE = HERE.parent / 'antt-archive-handoff-016'
FIXTURE_SHA = '8bcb220d8c8afca6216bc6edde9b231100b202db0f23e317378940a947f58396'
SPEC_SHA = 'f83a97b6ae9de8a8768f58a923497811c6fb761452b24c08549797d82e63576f'


def typed_equivalent(native_input):
    prior = contract.discourse.decode_transcript(native_input['prior'])
    combined = contract.discourse.decode_transcript(native_input['prior'] + '\n' + native_input['append'])
    return {'prior': prior, 'append': combined['records'][len(prior['records']):],
            'contract': native_input['contract']}


class TypedRoleInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = (HERE / 'typed-author-cases.json').read_bytes()
        if hashlib.sha256(raw).hexdigest() != FIXTURE_SHA:
            raise AssertionError('independent typed fixture SHA mismatch')
        cls.fixture = json.loads(raw)
        cls.script = HERE / 'task_role_contract.py'

    def test_exact_independent_api_controls_no_mutation(self):
        self.assertEqual(hashlib.sha256((HERE / 'typed-json.md').read_bytes()).hexdigest(), SPEC_SHA)
        self.assertEqual(len(self.fixture['cases']), 30)
        self.assertEqual(self.fixture['source_task_commit'], '6fc82e8ed3c7db8edd879d0e847c10d34f3c6765')
        self.assertEqual(self.fixture['source_fixture_sha256'], '7aa695a6828c99b7eeafa49824a83ce220c42cd1dcb8900399a61060b4a449c7')
        tally = {'accepted': 0, 'role_refused': 0, 'stale': 0, 'bad_prior': 0, 'bad_append': 0, 'malformed': 0}
        for c in self.fixture['cases']:
            with self.subTest(case=c['name']):
                data = copy.deepcopy(c['input'])
                exp = c['expected']
                if exp == {'exception': 'ValueError'}:
                    with self.assertRaises(ValueError):
                        contract.check_typed_append(**data)
                    tally['malformed'] += 1
                else:
                    got = contract.check_typed_append(**data)
                    self.assertEqual(got, exp)
                    if got['contract_valid']:
                        tally['accepted'] += 1
                    elif got['prior_binding_match'] is False:
                        tally['stale'] += 1
                    elif got['prior_binding_match'] is None:
                        tally['bad_prior'] += 1
                    elif not got['structural_valid']:
                        tally['bad_append'] += 1
                    else:
                        tally['role_refused'] += 1
                self.assertEqual(data, c['input'])
        self.assertEqual(tally, {'accepted': 5, 'role_refused': 5, 'stale': 2, 'bad_prior': 8, 'bad_append': 9, 'malformed': 1})

    def test_exact_independent_cli_all_controls_and_duplicate_keys(self):
        cmd = [sys.executable, str(self.script), '--typed-json']
        for c in self.fixture['cases']:
            with self.subTest(case=c['name']):
                q = subprocess.run(cmd, input=json.dumps(c['input']).encode(), capture_output=True, timeout=5)
                exp = c['expected']
                if exp == {'exception': 'ValueError'}:
                    self.assertEqual((q.returncode, q.stdout), (2, b''))
                    self.assertTrue(q.stderr)
                else:
                    self.assertEqual(q.returncode, 0 if exp['contract_valid'] else 2)
                    self.assertEqual(json.loads(q.stdout), exp)
                    self.assertEqual(q.stderr, b'')
        self.assertEqual(len(self.fixture['cli_controls']), 2)
        for c in self.fixture['cli_controls']:
            with self.subTest(control=c['name']):
                q = subprocess.run(cmd, input=c['raw'].encode(), capture_output=True, timeout=5)
                self.assertEqual(q.returncode, c['expected']['exit'])
                self.assertEqual(q.stdout.decode(), c['expected']['stdout'])
                self.assertTrue(q.stderr)

    def test_all_structurally_representable_legacy_fixture_cases(self):
        count = 0
        for path in (OLD / 'author-cases.json', HERE / 'author-cases.json'):
            f = json.loads(path.read_bytes())
            for original in f['cases']:
                with self.subTest(fixture=str(path.parent.name), case=original['name']):
                    x = copy.deepcopy(original['input'])
                    if x['contract'].get('profile') == 'NOEMA-TASK-ROLE-CONTRACT/0.1':
                        x['contract']['profile'] = contract.PROFILE
                    try:
                        typed = typed_equivalent(x)
                    except (ValueError, TypeError):
                        # A malformed/structurally invalid native transcript is not
                        # necessarily representable as a normalized typed object.
                        # Independent typed fixtures exercise these boundaries.
                        continue
                    try:
                        expected = contract.check_append(**x)
                    except ValueError:
                        with self.assertRaises(ValueError):
                            contract.check_typed_append(**typed)
                    else:
                        self.assertEqual(contract.check_typed_append(**typed), expected)
                    count += 1
        self.assertEqual(count, 58)

    def test_actual_antt_role_substage_all_fifteen(self):
        task_raw = (ARCHIVE / 'task.json').read_bytes()
        frozen = (ARCHIVE / 'author-cases.json').read_bytes()
        self.assertEqual(hashlib.sha256(task_raw).hexdigest(), 'e059cb0eb144e9327445f4bb6c9fd57422eed4c4d187dd45f221cf39105809dc')
        self.assertEqual(hashlib.sha256(frozen).hexdigest(), '7aa695a6828c99b7eeafa49824a83ce220c42cd1dcb8900399a61060b4a449c7')
        task = json.loads(task_raw)
        cases = json.loads(frozen)['cases']
        # Existing experiment's syntactic row reader allows the undefined old
        # target control to be represented without validating full structure.
        spec = importlib.util.spec_from_file_location('_typed_parity_archive', ARCHIVE / 'handoff.py')
        archive = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = archive
        spec.loader.exec_module(archive)
        prior = contract.discourse.decode_transcript(task['prior'])
        self.assertEqual(len(cases), 15)
        for c in cases:
            with self.subTest(case=c['id']):
                expected = contract.check_append(task['prior'], c['append'], task['contract'])
                got = contract.check_typed_append(prior, archive.append_rows(c['append']), task['contract'])
                self.assertEqual(got, expected)
                if c['id'] == 'false-negative-independent-check':
                    self.assertTrue(got['contract_valid'])
                    self.assertFalse(got['truth_verified'])

    def test_native_default_and_typed_cli_byte_identical(self):
        cases = {c['name']: c['input'] for c in json.loads((HERE / 'author-cases.json').read_bytes())['cases']}
        for name in ('baseline_exact_old_claim', 'crossed_prior_claim'):
            with self.subTest(case=name):
                x = cases[name]
                typed = typed_equivalent(x)
                a = subprocess.run([sys.executable, str(self.script)], input=json.dumps(x).encode(), capture_output=True, timeout=5)
                b = subprocess.run([sys.executable, str(self.script), '--typed-json'], input=json.dumps(typed).encode(), capture_output=True, timeout=5)
                self.assertEqual((a.returncode, a.stdout, a.stderr), (b.returncode, b.stdout, b.stderr))
                self.assertTrue(a.stdout)

    def test_typed_object_key_order_does_not_change_native_pin(self):
        x = self.fixture['cases'][0]['input']
        self.assertTrue(self.fixture['cases'][0]['expected']['contract_valid'])
        data = copy.deepcopy(x)
        data['prior'] = dict(reversed(list(data['prior'].items())))
        data['prior']['records'] = [dict(reversed(list(r.items()))) for r in data['prior']['records']]
        data['append'] = [dict(reversed(list(r.items()))) for r in data['append']]
        self.assertEqual(contract.check_typed_append(**data), self.fixture['cases'][0]['expected'])


if __name__ == '__main__':
    unittest.main()
