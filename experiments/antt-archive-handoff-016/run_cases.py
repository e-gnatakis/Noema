"""Replay the 15 independently authored controls on all three carrier paths."""
import argparse
import hashlib
import json
from pathlib import Path
import collections
import handoff

HERE = Path(__file__).parent
FIXTURE_SHA = '7aa695a6828c99b7eeafa49824a83ce220c42cd1dcb8900399a61060b4a449c7'


def project_hash(value):
    if value is None:
        return None
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


def run(task, bodies, fixture_raw):
    handoff.require(hashlib.sha256(fixture_raw).hexdigest() == FIXTURE_SHA == task['independent_fixture_sha256'], 'author fixture pin')
    fixture = handoff.strict_json(fixture_raw)
    handoff.require(fixture['prior'] == task['prior'] and fixture['prior_sha256'] == task['prior_sha256'], 'independent prior mismatch')
    handoff.require(fixture['source_pins'] == [{k: p[k] for k in ('url', 'sha256', 'blob')} for p in task['source_pins'].values()], 'independent source pins mismatch')
    literal = handoff.literal_archive_values(task, bodies)
    expected_truth = fixture['expected_truth']
    handoff.require(literal == {role: 'affirm' if expected_truth[name] else 'deny' for role, name in
                    zip(handoff.ARCHIVE_ROLES, ('workflow', 'positive', 'negative_present', 'negative_checked'))}, 'independent archive oracle mismatch')
    cases = []
    accepted = {}
    incorrect_target = None
    stages = collections.Counter()
    structural_admissions = 0
    prevented = 0
    role_only_false_admissions = 0
    handoff.require(len(fixture['cases']) == 15 and len({c['id'] for c in fixture['cases']}) == 15, 'fixture case count')
    for c in fixture['cases']:
        results = {arm: handoff.evaluate(arm, handoff.render_arm(arm, c['append']), task, bodies) for arm in handoff.ARMS}
        v = results['native']
        handoff.require(all(other == v for other in results.values()), 'complete carrier outcome mismatch: ' + c['id'])
        expected = c['expected']
        stage = 'STRUCTURAL_INVALID' if expected['stage'] == 'INVALID' else expected['stage']
        errors = v['role_result']['errors'] if v['stage'] == 'ROLE_REFUSED' else v['archive_errors'] if v['stage'] == 'ARCHIVE_REFUSED' else []
        handoff.require(v['stage'] == stage and errors == expected['errors'], 'frozen stage or error mismatch: ' + c['id'])
        handoff.require((v['export'] is not None) == (stage == 'ACCEPTED'), 'strong export invariant')
        structural = v['structural_only_export']
        if structural is not None:
            structural_admissions += 1
            if stage != 'ACCEPTED':
                prevented += 1
        if stage == 'ARCHIVE_REFUSED':
            handoff.require(v['role_result']['contract_valid'] is True, 'role-only admission invariant')
            role_only_false_admissions += 1
        if stage == 'ACCEPTED':
            accepted[c['id']] = v['export']
        if c['id'] == 'wrong-prior-target':
            incorrect_target = structural
        stages[stage] += 1
        cases.append(dict(id=c['id'], expected_stage=expected['stage'], observed_stage=stage,
                          errors=errors, all_three_complete_results_equal=True,
                          structural_only_export_sha256=project_hash(structural),
                          strong_export_sha256=project_hash(v['export']),
                          structural_claim_states=None if structural is None else {r['id']: r['state'] for r in structural['claims']},
                          role_valid=None if v['role_result'] is None else v['role_result']['contract_valid'],
                          archive_checked=v['archive_checked']))
    handoff.require(stages == {'ACCEPTED': 3, 'ROLE_REFUSED': 8, 'ARCHIVE_REFUSED': 3, 'STRUCTURAL_INVALID': 1}, 'unexpected fixture tally')
    handoff.require(structural_admissions == 14 and prevented == 11 and role_only_false_admissions == 3, 'admission tally')
    handoff.require(accepted['baseline'] == accepted['explicit-corrected-resubmission'], 'explicit repair resubmission mismatch')
    # Fresh ID acceptance is independent from preserving the prior history.
    for export in accepted.values():
        states = {c['id']: c['state'] for c in export['claims']}
        handoff.require(states['c1'] == 'superseded' and states['c2'] == 'active', 'wrong historical entry changed')
    handoff.require(incorrect_target is not None and
                    {c['id']: c['state'] for c in incorrect_target['claims']}['c1'] == 'active' and
                    {c['id']: c['state'] for c in incorrect_target['claims']}['c2'] == 'superseded', 'counterfactual does not show wrong target')
    return dict(profile='NOEMA-ARCHIVE-HANDOFF-016-OBSERVATION/0.1',
                task_sha256=handoff.TASK_SHA, fixture_sha256=FIXTURE_SHA,
                exact_source_pins=task['source_pins'], source_bytes_verified=True,
                carrier_paths=list(handoff.ARMS), all_three_complete_results_equal=True,
                metrics_per_carrier=dict(independent_cases=15, structural_only_candidate_exports=structural_admissions,
                    structural_only_wrong_candidate_exports_prevented=prevented, role_refusals=stages['ROLE_REFUSED'],
                    additional_archive_refusals_after_role_pass=role_only_false_admissions,
                    structural_refusals=stages['STRUCTURAL_INVALID'], accepted_local_candidate_exports=stages['ACCEPTED'],
                    explicit_corrected_test_resubmissions_accepted=1),
                cases=cases, accepted_exports=accepted, wrong_target_structural_only_counterfactual=incorrect_target,
                source_literal_fidelity_only=True, source_authenticated=False, canonical_promotion_authorized=False,
                scientific_truth_established=False, authorization_established=False,
                limits='Three matched carrier paths execute the same 15 independently designed controls on one constructed tracker handoff grounded in actual pinned archived source reports. This counts deliberately wrong candidates prevented, not statistical error rates or production incidents. Accepted baseline, fresh IDs and explicit corrected resubmission are test cases, not three independent scientific results. No human time estimate, automatic repair, new model invocation or registry mutation. Strong JSON and controlled English use the same semantic gate; equal results do not prove a native language advantage.')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--e1', required=True)
    p.add_argument('--e2', required=True)
    p.add_argument('--e3', required=True)
    a = p.parse_args()
    task = handoff.load_task()
    bodies = {k: Path(getattr(a, k)).read_bytes() for k in ('e1', 'e2', 'e3')}
    print(json.dumps(run(task, bodies, (HERE / 'author-cases.json').read_bytes()), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
