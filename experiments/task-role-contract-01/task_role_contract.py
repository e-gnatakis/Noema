"""Bounded explicit task role/reference contract over unchanged DISCOURSE/0.1."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

_spec=importlib.util.spec_from_file_location('_task_role_discourse',Path(__file__).resolve().parents[1]/'discourse-01'/'discourse.py')
discourse=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=discourse;_spec.loader.exec_module(discourse)
lex=discourse.lex
PROFILE='NOEMA-TASK-ROLE-CONTRACT/0.1'
MAX_ROLES=32
MAX_TRANSCRIPT=discourse.MAX_TRANSCRIPT
MAX_INPUT=2*MAX_TRANSCRIPT+65536
SHA=re.compile(r'[0-9a-f]{64}')
EQUALS={'scope':{'dimension','target'},'source':{'url'},'claim':{'actor','mode','certainty','statement'}}


def require(condition):
    if not condition:raise ValueError('invalid role contract')


def closed(value,keys):
    require(type(value)is dict and set(value)==set(keys))


def ident(value):
    require(type(value)is str)
    return lex.ident(value)


def atom(value):
    require(type(value)is str)
    lex.atom(value)


def validate_statement_shape(value):
    require(type(value)is dict and type(value.get('kind'))is str and value['kind']in ('fact','count'))
    fields={'kind','predicate','subject'}if value['kind']=='fact'else{'kind','metric','unit'}
    closed(value,fields)
    for v in value.values():atom(v)


def validate_contract(contract):
    closed(contract,('profile','speaker','prior_sha256','roles'))
    require(contract['profile']==PROFILE)
    ident(contract['speaker'])
    pin=contract['prior_sha256'];require(type(pin)is str and SHA.fullmatch(pin)is not None)
    roles=contract['roles'];require(type(roles)is list and 1<=len(roles)<=MAX_ROLES)
    names={};prior_ids=set();new_count=0
    for rule in roles:
        require(type(rule)is dict and type(rule.get('origin'))is str and rule['origin']in ('new','prior'))
        prior=rule['origin']=='prior'
        closed(rule,('role','origin','type','equals','refs','id')if prior else('role','origin','type','equals','refs'))
        role=ident(rule['role']);require(role not in names)
        kind=rule['type'];require(type(kind)is str and kind in EQUALS and (not prior or kind in ('scope','source')))
        names[role]=kind
        if prior:
            record_id=ident(rule['id']);require(record_id not in prior_ids);prior_ids.add(record_id)
        else:new_count+=1
        eq=rule['equals'];closed(eq,EQUALS[kind]|({'speaker'}if prior else set()))
        if prior:ident(eq['speaker'])
        if kind=='scope':atom(eq['dimension']);atom(eq['target'])
        elif kind=='source':atom(eq['url']);lex.url(eq['url'])
        else:
            ident(eq['actor'])
            for k in ('mode','certainty'):require(type(eq[k])is str and eq[k]in discourse.ENUM[k])
            validate_statement_shape(eq['statement'])
        refs=rule['refs']
        if kind!='claim':closed(refs,())
        else:
            closed(refs,('scope','evidence'));ident(refs['scope'])
            evidence=refs['evidence'];require(type(evidence)is list and 1<=len(evidence)<=16)
            for name in evidence:ident(name)
            require(len(set(evidence))==len(evidence))
    require(new_count>=1)
    for rule in roles:
        if rule['type']=='claim':
            refs=rule['refs'];require(names.get(refs['scope'])=='scope'and all(names.get(x)=='source'for x in refs['evidence']))
    return roles


def result(binding,structural,errors,bindings=None):
    valid=binding is True and structural is True and not errors
    return {'prior_binding_match':binding,'structural_valid':structural,'contract_valid':valid,'errors':errors,
            'role_bindings':dict(bindings)if valid else{},'truth_verified':False,'authorization_established':False}


def _bounded_text(value):
    if type(value)is not str or not value or len(value)>MAX_TRANSCRIPT:raise ValueError('invalid text')
    raw=value.encode('utf-8');require(len(raw)<=MAX_TRANSCRIPT);return raw


def _matches(rule,record):
    if record['type']!=rule['type']:return False
    for key,wanted in rule['equals'].items():
        actual=record.get(key)
        if key=='statement':
            if type(actual)is not dict or any(actual.get(k)!=v for k,v in wanted.items()):return False
        elif actual!=wanted:return False
    return True


def check_append(prior,append,contract):
    roles=validate_contract(contract)
    try:prior_bytes=_bounded_text(prior)
    except (ValueError,TypeError,UnicodeError):return result(None,False,[{'code':'STRUCTURAL_INVALID'}])
    if hashlib.sha256(prior_bytes).hexdigest()!=contract['prior_sha256']:
        return result(False,None,[{'code':'PRIOR_MISMATCH'}])
    try:
        append_bytes=_bounded_text(append)
        require(len(prior_bytes)+1+len(append_bytes)<=MAX_TRANSCRIPT)
        before=discourse.decode_transcript(prior)
        after=discourse.decode_transcript(prior+'\n'+append)
    except (ValueError,TypeError,UnicodeError,OverflowError,RecursionError):
        return result(True,False,[{'code':'STRUCTURAL_INVALID'}])
    old={r['id']:r for r in before['records']};new=after['records'][len(before['records']):]
    matched={};errors=[]
    for rule in roles:
        role=rule['role']
        if rule['origin']=='prior':
            record=old.get(rule['id'])
            if record is None or not _matches(rule,record):errors.append({'code':'PRIOR_ROLE_MISMATCH','role':role})
            else:matched[role]=record
        else:
            candidates=[r for r in new if r['speaker']==contract['speaker']and _matches(rule,r)]
            if len(candidates)!=1:
                errors.append({'code':'ROLE_CARDINALITY_MISMATCH','role':role,'expected':1,'observed':len(candidates)})
            else:matched[role]=candidates[0]
    if errors:return result(True,True,errors)
    # Assignment is independently anchored; references must not choose the role.
    assigned={}
    for rule in roles:
        if rule['origin']=='new':
            role=rule['role'];record_id=matched[role]['id']
            if record_id in assigned:errors.append({'code':'ROLE_COLLISION','role':role,'other_role':assigned[record_id]})
            else:assigned[record_id]=role
    if errors:return result(True,True,errors)
    unassigned=sum(r['id']not in assigned for r in new)
    if unassigned:return result(True,True,[{'code':'UNEXPECTED_RECORDS','observed':unassigned}])
    for rule in roles:
        if rule['type']!='claim':continue
        role=rule['role'];record=matched[role];refs=rule['refs']
        expected_scope=matched[refs['scope']]['id']
        if record['scope']!=expected_scope:
            errors.append({'code':'REFERENCE_MISMATCH','role':role,'field':'scope','expected_roles':[refs['scope']],'observed':record['scope']})
        expected_evidence=[matched[x]['id']for x in refs['evidence']]
        if record['evidence']!=expected_evidence:
            errors.append({'code':'REFERENCE_MISMATCH','role':role,'field':'evidence','expected_roles':list(refs['evidence']),'observed':record['evidence']})
    return result(True,True,errors,{name:record['id']for name,record in matched.items()})


def unique_pairs(pairs):
    value={}
    for k,v in pairs:
        require(k not in value);value[k]=v
    return value


def reject_constant(_):raise ValueError('invalid JSON constant')


def main():
    try:
        raw=sys.stdin.buffer.read(MAX_INPUT+1);require(len(raw)<=MAX_INPUT)
        data=json.loads(raw.decode('utf-8'),object_pairs_hook=unique_pairs,parse_constant=reject_constant)
        closed(data,('prior','append','contract'))
        checked=check_append(**data)
    except (ValueError,TypeError,UnicodeError,RecursionError,OverflowError):
        print('Invalid task role contract or input',file=sys.stderr);return 2
    print(json.dumps(checked,ensure_ascii=True,indent=2));return 0 if checked['contract_valid']else 2


if __name__=='__main__':raise SystemExit(main())
