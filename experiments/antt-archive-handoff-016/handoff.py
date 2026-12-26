"""Bounded archival tracker handoff with symmetric semantic gates.

Existing DISCOURSE/0.1 and role-contract /0.2 are unchanged. These adapters
compare only the explicit scope/source/fact/correct records in experiment 016.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('_handoff016_role', HERE.parent / 'task-role-contract-02' / 'task_role_contract.py')
role_api = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = role_api
_spec.loader.exec_module(role_api)
discourse = role_api.discourse
lex = discourse.lex
TASK_SHA = 'e059cb0eb144e9327445f4bb6c9fd57422eed4c4d187dd45f221cf39105809dc'
TYPES = {'scope', 'source', 'claim', 'correct'}
ARMS = ('native', 'json', 'english')
ARCHIVE_ROLES = ('updated_tracker', 'positive_checked', 'negative_present', 'negative_independent')
THEOREM = 'axiomfixture.nat_add_zero'
MAX_TEXT = discourse.MAX_TRANSCRIPT


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict_json(text):
    def pairs(xs):
        obj = {}
        for k, v in xs:
            require(k not in obj, 'duplicate JSON key')
            obj[k] = v
        return obj
    def constant(_):
        raise ValueError('invalid JSON constant')
    return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)


def load_task(raw=None):
    if raw is None:
        raw = (HERE / 'task.json').read_bytes()
    require(type(raw) is bytes and sha(raw) == TASK_SHA, 'task pin mismatch')
    p = strict_json(raw)
    require(sha(p['prior'].encode()) == p['prior_sha256'], 'prior pin mismatch')
    return p


def check_text(raw):
    require(type(raw) is str and raw and len(raw.encode('utf-8')) <= MAX_TEXT, 'invalid/big carrier text')


def append_rows(native_append):
    """Syntactic record parsing without ledger-wide validation.

    This lets all three arms carry the same syntactically valid but invalid
    backward-reference test, rather than filtering the bad case in rendering.
    """
    check_text(native_append)
    rows = []
    for line in native_append.splitlines():
        tree = lex.tree_of(line)
        require(len(tree) >= 3 and type(tree[0]) is str and tree[0] in TYPES, 'bounded record kind')
        k, i, s, *fields = tree
        lex.ident(i)
        lex.ident(s)
        require(len(fields) == len(discourse.F[k]), 'record field count')
        record = dict(type=k, id=i, speaker=s, **{key: discourse.field(key, value) for key, value in zip(discourse.F[k], fields)})
        if k == 'claim':
            require(record['statement']['kind'] == 'fact', 'bounded fact claim')
        rows.append(record)
    require(rows and len(rows) <= 128 and native_append == '\n'.join(native_append.splitlines()), 'noncanonical newlines/record count')
    return rows


def english_render(r):
    k, i, s = r['type'], r['id'], r['speaker']
    if k == 'scope':
        return f"Scope {i} by {s}: dimension {r['dimension']}; target {r['target']}."
    if k == 'source':
        return f"Source {i} by {s}: {r['url']}"
    if k == 'claim':
        st = r['statement']
        return f"Claim {i} by {s}; actor {r['actor']}; mode {r['mode']}; certainty {r['certainty']}; scope {r['scope']}; fact predicate {st['predicate']}; subject {st['subject']}; polarity {st['polarity']}; evidence {','.join(r['evidence'])}."
    if k == 'correct':
        return f"Correction {i} by {s}; actor {r['actor']}; old {r['old']}; new {r['new']}; evidence {','.join(r['evidence'])}."
    raise ValueError('unsupported experiment record kind')


def english_parse(text):
    check_text(text)
    rows = []
    for line in text.splitlines():
        m = re.fullmatch(r'Scope (\S+) by (\S+): dimension (\S+); target (\S+)\.', line)
        if m:
            rows.append(dict(type='scope', id=m[1], speaker=m[2], dimension=m[3], target=m[4])); continue
        m = re.fullmatch(r'Source (\S+) by (\S+): (https://\S+)', line)
        if m:
            rows.append(dict(type='source', id=m[1], speaker=m[2], url=m[3])); continue
        m = re.fullmatch(r'Claim (\S+) by (\S+); actor (\S+); mode (\S+); certainty (\S+); scope (\S+); fact predicate (\S+); subject (\S+); polarity (\S+); evidence ([^\s.]+)\.', line)
        if m:
            rows.append(dict(type='claim', id=m[1], speaker=m[2], actor=m[3], mode=m[4], certainty=m[5], scope=m[6], statement=dict(kind='fact', predicate=m[7], subject=m[8], polarity=m[9]), evidence=m[10].split(','))); continue
        m = re.fullmatch(r'Correction (\S+) by (\S+); actor (\S+); old (\S+); new (\S+); evidence ([^\s.]+)\.', line)
        if m:
            rows.append(dict(type='correct', id=m[1], speaker=m[2], actor=m[3], old=m[4], new=m[5], evidence=m[6].split(','))); continue
        raise ValueError('controlled English record shape')
    require(rows and len(rows) <= 128 and text == '\n'.join(english_render(r) for r in rows), 'noncanonical English')
    return rows


def render_arm(arm, native_append):
    rows = append_rows(native_append)
    if arm == 'native':
        return native_append
    if arm == 'json':
        return json.dumps(rows, separators=(',', ':'), ensure_ascii=False)
    if arm == 'english':
        return '\n'.join(english_render(r) for r in rows)
    raise ValueError('unknown carrier')


def decode_arm(arm, raw, prior):
    check_text(raw)
    old = discourse.decode_transcript(prior)
    if arm == 'native':
        append_rows(raw)
        full = prior + '\n' + raw
        normalized = discourse.decode_transcript(full)
    else:
        if arm == 'json':
            rows = strict_json(raw)
        elif arm == 'english':
            rows = english_parse(raw)
        else:
            raise ValueError('unknown carrier')
        require(type(rows) is list and 1 <= len(rows) <= 128, 'append record count')
        require(all(type(r) is dict and type(r.get('type')) is str and r['type'] in TYPES and
                    (r['type'] != 'claim' or type(r.get('statement')) is dict and r['statement'].get('kind') == 'fact') for r in rows), 'bounded typed records')
        full = discourse.encode_transcript({**old, 'records': old['records'] + rows})
        normalized = discourse.decode_transcript(full)
        require(normalized['records'] == old['records'] + rows, 'typed transport changed records')
    require(discourse.encode_transcript(normalized) == full, 'exact canonical roundtrip')
    require(full.startswith(prior + '\n'), 'prior changed')
    return full[len(prior)+1:], normalized


def local_export(normalized):
    """Actual deterministic local downstream candidate; never write a registry."""
    rs = normalized['records']
    state = discourse.ledger(rs)
    scopes = {r['id']: dict(dimension=r['dimension'], target=r['target']) for r in rs if r['type'] == 'scope'}
    sources = {r['id']: r['url'] for r in rs if r['type'] == 'source'}
    claims = []
    corrections = []
    for r in rs:
        if r['type'] == 'claim':
            claims.append(dict(id=r['id'], speaker=r['speaker'], actor=r['actor'], mode=r['mode'], certainty=r['certainty'],
                               scope=scopes[r['scope']], statement=r['statement'], evidence=[sources[x] for x in r['evidence']],
                               state=state['claim_states'][r['id']]))
        elif r['type'] == 'correct':
            corrections.append(dict(id=r['id'], actor=r['actor'], old=r['old'], new=r['new'], evidence=[sources[x] for x in r['evidence']]))
    return dict(profile='NOEMA-LOCAL-ARCHIVE-TRACKER-CANDIDATE/016', claims=claims, corrections=corrections,
                successors=state['successors'], canonical_promotion_authorized=False,
                scientific_truth_established=False, authorization_established=False)


def literal_archive_values(task, bodies):
    """Reproduce only explicit reported propositions from exact pinned bodies."""
    require(type(bodies) is dict and set(bodies) == {'e1', 'e2', 'e3'}, 'missing archive body')
    for key, pin in task['source_pins'].items():
        raw = bodies[key]
        require(type(raw) is bytes and len(raw) == pin['bytes'] and sha(raw) == pin['sha256'], 'archive source pin mismatch')
    h1 = bodies['e1'].decode('utf-8')
    h2 = bodies['e2'].decode('utf-8')
    require('remains **NOT_RUN**' in h1 and '**Status: proposed, not executed.**' in h2, 'historical source marker unavailable')
    observation = strict_json(bodies['e3'])
    p = observation['positive']['slow']
    n = observation['negative']['slow']
    actual = observation['actual_execution']
    negind = n['independently_checked_rejected_source_proof']
    require(type(actual) is bool and type(negind) is bool, 'literal boolean unavailable')
    require(type(p['shown_statement']) is str and p['shown_statement'].startswith('"' + THEOREM + '" :') and
            p['exit'] == 0 and p['kernel'] == 'proved' and p['last_line'] == 'passed', 'positive named check unavailable')
    require(n['named_definition_missing'] == THEOREM and n['inputs_not_whole'] is True and n['exit'] == 1,
            'negative named declaration observation unavailable')
    return dict(updated_tracker='affirm' if actual else 'deny',
                positive_checked='affirm', negative_present='deny',
                negative_independent='affirm' if negind else 'deny')


def result(stage, structural_only_export=None, role_result=None, archive_checked=False, archive_errors=None, export=None):
    return dict(stage=stage, structural_valid=structural_only_export is not None, structural_only_export=structural_only_export,
                role_result=role_result, archive_checked=archive_checked, archive_errors=archive_errors or [],
                export=export, scientific_truth_established=False, authorization_established=False,
                canonical_promotion_authorized=False)


def evaluate(arm, raw, task, bodies):
    try:
        canonical, normalized = decode_arm(arm, raw, task['prior'])
    except (ValueError, KeyError, TypeError, UnicodeError, RecursionError, OverflowError):
        return result('STRUCTURAL_INVALID')
    baseline = local_export(normalized)
    roles = role_api.check_append(task['prior'], canonical, task['contract'])
    if not roles['contract_valid']:
        return result('ROLE_REFUSED', baseline, roles)
    try:
        wanted = literal_archive_values(task, bodies)
    except (ValueError, KeyError, TypeError, UnicodeError, RecursionError, OverflowError):
        return result('SOURCE_UNAVAILABLE', baseline, roles)
    by_id = {r['id']: r for r in normalized['records']}
    errors = []
    for role in ARCHIVE_ROLES:
        observed = by_id[roles['role_bindings'][role]]['statement']['polarity']
        if observed != wanted[role]:
            errors.append(dict(role=role, field='polarity', expected=wanted[role], observed=observed))
    if errors:
        return result('ARCHIVE_REFUSED', baseline, roles, True, errors)
    return result('ACCEPTED', baseline, roles, True, export=baseline)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--arm', choices=ARMS, required=True)
    p.add_argument('--e1', required=True)
    p.add_argument('--e2', required=True)
    p.add_argument('--e3', required=True)
    a = p.parse_args()
    task = load_task()
    try:
        bodies = {k: Path(getattr(a, k)).read_bytes() for k in ('e1', 'e2', 'e3')}
    except OSError:
        bodies = {}
    raw = sys.stdin.buffer.read(MAX_TEXT + 1)
    try:
        checked = evaluate(a.arm, raw.decode('utf-8'), task, bodies)
    except UnicodeError:
        checked = result('STRUCTURAL_INVALID')
    print(json.dumps(checked, ensure_ascii=False, indent=2))
    return 0 if checked['stage'] == 'ACCEPTED' else 2


if __name__ == '__main__':
    raise SystemExit(main())
