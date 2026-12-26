"""Bounded correction-target contract over the unchanged DISCOURSE/0.1 ledger."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

# Reuse the pinned predecessor's lexical helpers and exact result shape.
_spec = importlib.util.spec_from_file_location(
    '_role_contract_v1', Path(__file__).resolve().parents[1] / 'task-role-contract-01' / 'task_role_contract.py')
base = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = base
_spec.loader.exec_module(base)
discourse = base.discourse
require, closed, ident, atom = base.require, base.closed, base.ident, base.atom
PROFILE = 'NOEMA-TASK-ROLE-CONTRACT/0.2'
EQUALS = {**base.EQUALS, 'correct': {'actor'}}


def _evidence(value):
    require(type(value) is list and 1 <= len(value) <= 16)
    for name in value:
        ident(name)
    require(len(set(value)) == len(value))


def validate_contract(contract):
    closed(contract, ('profile', 'speaker', 'prior_sha256', 'roles'))
    require(contract['profile'] == PROFILE)
    ident(contract['speaker'])
    pin = contract['prior_sha256']
    require(type(pin) is str and base.SHA.fullmatch(pin) is not None)
    roles = contract['roles']
    require(type(roles) is list and 1 <= len(roles) <= base.MAX_ROLES)
    names = {}
    prior_ids = set()
    new_count = 0
    for rule in roles:
        require(type(rule) is dict and type(rule.get('origin')) is str and rule['origin'] in ('new', 'prior'))
        prior = rule['origin'] == 'prior'
        keys = ('role', 'origin', 'type', 'equals', 'refs')
        closed(rule, keys + ('id',) if prior else keys)
        role = ident(rule['role'])
        require(role not in names)
        kind = rule['type']
        require(type(kind) is str and kind in EQUALS and (not prior or kind != 'correct'))
        names[role] = (rule['origin'], kind)
        if prior:
            record_id = ident(rule['id'])
            require(record_id not in prior_ids)
            prior_ids.add(record_id)
        else:
            new_count += 1
        eq = rule['equals']
        closed(eq, EQUALS[kind] | ({'speaker'} if prior else set()))
        if prior:
            ident(eq['speaker'])
        if kind == 'scope':
            atom(eq['dimension'])
            atom(eq['target'])
        elif kind == 'source':
            atom(eq['url'])
            base.lex.url(eq['url'])
        else:
            ident(eq['actor'])
            if kind == 'claim':
                for key in ('mode', 'certainty'):
                    require(type(eq[key]) is str and eq[key] in discourse.ENUM[key])
                base.validate_statement_shape(eq['statement'])
        refs = rule['refs']
        if prior or kind in ('scope', 'source'):
            closed(refs, ())
        elif kind == 'claim':
            closed(refs, ('scope', 'evidence'))
            ident(refs['scope'])
            _evidence(refs['evidence'])
        else:
            closed(refs, ('old', 'new', 'evidence'))
            ident(refs['old'])
            ident(refs['new'])
            _evidence(refs['evidence'])
    require(new_count >= 1)
    for rule in roles:
        if rule['origin'] == 'prior' or rule['type'] in ('scope', 'source'):
            continue
        refs = rule['refs']
        if rule['type'] == 'claim':
            require(names.get(refs['scope'], (None, None))[1] == 'scope')
        else:
            require(names.get(refs['old']) == ('prior', 'claim'))
            require(names.get(refs['new']) == ('new', 'claim'))
        require(all(names.get(name, (None, None))[1] == 'source' for name in refs['evidence']))
    return roles


def check_append(prior, append, contract):
    roles = validate_contract(contract)
    try:
        prior_bytes = base._bounded_text(prior)
    except (ValueError, TypeError, UnicodeError):
        return base.result(None, False, [{'code': 'STRUCTURAL_INVALID'}])
    if hashlib.sha256(prior_bytes).hexdigest() != contract['prior_sha256']:
        return base.result(False, None, [{'code': 'PRIOR_MISMATCH'}])
    try:
        append_bytes = base._bounded_text(append)
        require(len(prior_bytes) + 1 + len(append_bytes) <= base.MAX_TRANSCRIPT)
        before = discourse.decode_transcript(prior)
        after = discourse.decode_transcript(prior + '\n' + append)
    except (ValueError, TypeError, UnicodeError, OverflowError, RecursionError):
        return base.result(True, False, [{'code': 'STRUCTURAL_INVALID'}])

    old = {r['id']: r for r in before['records']}
    new = after['records'][len(before['records']):]
    matched, errors = {}, []
    for rule in roles:
        role = rule['role']
        if rule['origin'] == 'prior':
            record = old.get(rule['id'])
            if record is None or not base._matches(rule, record):
                errors.append({'code': 'PRIOR_ROLE_MISMATCH', 'role': role})
            else:
                matched[role] = record
        else:
            candidates = [r for r in new if r['speaker'] == contract['speaker'] and base._matches(rule, r)]
            if len(candidates) != 1:
                errors.append({'code': 'ROLE_CARDINALITY_MISMATCH', 'role': role, 'expected': 1, 'observed': len(candidates)})
            else:
                matched[role] = candidates[0]
    if errors:
        return base.result(True, True, errors)

    # References cannot choose among independent candidate records.
    assigned = {}
    for rule in roles:
        if rule['origin'] == 'new':
            role = rule['role']
            record_id = matched[role]['id']
            if record_id in assigned:
                errors.append({'code': 'ROLE_COLLISION', 'role': role, 'other_role': assigned[record_id]})
            else:
                assigned[record_id] = role
    if errors:
        return base.result(True, True, errors)
    unassigned = sum(r['id'] not in assigned for r in new)
    if unassigned:
        return base.result(True, True, [{'code': 'UNEXPECTED_RECORDS', 'observed': unassigned}])

    for rule in roles:
        if rule['origin'] == 'prior' or rule['type'] in ('scope', 'source'):
            continue
        role = rule['role']
        record = matched[role]
        fields = ('scope', 'evidence') if rule['type'] == 'claim' else ('old', 'new', 'evidence')
        for field in fields:
            names = rule['refs'][field] if field == 'evidence' else [rule['refs'][field]]
            expected = [matched[name]['id'] for name in names]
            if field != 'evidence':
                expected = expected[0]
            if record[field] != expected:
                errors.append({'code': 'REFERENCE_MISMATCH', 'role': role, 'field': field,
                               'expected_roles': list(names), 'observed': record[field]})
    return base.result(True, True, errors, {name: record['id'] for name, record in matched.items()})


def check_typed_append(prior, append, contract):
    """Apply the existing role gate to exact normalized DISCOURSE/0.1 records.

    The caller's prior pin still binds canonical native bytes, never JSON
    serialization. This adapter does not generate or replace a prior pin.
    """
    validate_contract(contract)
    try:
        require(type(prior) is dict)
        participants = prior.get('participants')
        records = prior.get('records')
        require(type(participants) is list and 2 <= len(participants) <= 16)
        require(type(records) is list and 1 <= len(records) <= 128)
        prior_wire = discourse.encode_transcript(prior)
        prior_bytes = base._bounded_text(prior_wire)
    except (ValueError, TypeError, UnicodeError, OverflowError, RecursionError):
        return base.result(None, False, [{'code': 'STRUCTURAL_INVALID'}])
    if hashlib.sha256(prior_bytes).hexdigest() != contract['prior_sha256']:
        return base.result(False, None, [{'code': 'PRIOR_MISMATCH'}])
    try:
        require(type(append) is list and 1 <= len(append) <= 128 - len(records))
        complete = discourse.encode_transcript({**prior, 'records': records + append})
        prefix = prior_wire + '\n'
        require(complete.startswith(prefix))
        append_wire = complete[len(prefix):]
    except (ValueError, TypeError, UnicodeError, OverflowError, RecursionError):
        return base.result(True, False, [{'code': 'STRUCTURAL_INVALID'}])
    return check_append(prior_wire, append_wire, contract)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Existing /0.2 task role-reference gate')
    parser.add_argument('--typed-json', action='store_true',
                        help='prior is a normalized DISCOURSE/0.1 object; append is its ordered record list')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.buffer.read(base.MAX_INPUT + 1)
        require(len(raw) <= base.MAX_INPUT)
        data = json.loads(raw.decode('utf-8'), object_pairs_hook=base.unique_pairs, parse_constant=base.reject_constant)
        closed(data, ('prior', 'append', 'contract'))
        checked = check_typed_append(**data) if args.typed_json else check_append(**data)
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError):
        print('Invalid task role contract or input', file=sys.stderr)
        return 2
    print(json.dumps(checked, ensure_ascii=True, indent=2))
    return 0 if checked['contract_valid'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
