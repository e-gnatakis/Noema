"""Bounded optional CNF recorded-report contract; no proof or authority."""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

_spec=importlib.util.spec_from_file_location('_cnf_contract_row',Path(__file__).resolve().parents[1]/'row-schema-01'/'row_schema.py')
row=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=row;_spec.loader.exec_module(row)
MAX_JSON=512*1024
PROFILE='NOEMA-CNF-REPORT-CONTRACT/0.1'
BINDING='NOEMA-CNF-REPORT-BINDING/0.1'
ENVELOPE='NOEMA-CNF-BOUND-REPORTS/0.1'
SHA=re.compile(r'[0-9a-f]{64}')
CLAIM=re.compile(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,159}')
ID=re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,63}')
REF=re.compile(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,63}')
VAR=re.compile(r'[A-Za-z][A-Za-z0-9_]{0,31}')
REASON=re.compile(r'[a-z][a-z0-9_]{0,127}')
UINT=re.compile(r'0|[1-9][0-9]{0,8}')
FIELDS=('claim_id','assertion_sha256','evidence_sha256','report_sha256','evidence_kind','status','reason','unsatisfiability_established','satisfiability_established','verified_proof','satisfying_assignment','source_clause_count','literal_operations','solver_completeness_claimed','scientific_truth_established','producer_authenticated','canonical_promotion_authorized')
PINS=FIELDS[:4]
FLAGS=FIELDS[-4:]
BOOL=('unsatisfiability_established','satisfiability_established')+FLAGS
INTS=('source_clause_count','literal_operations')
OBJECTS=('verified_proof','satisfying_assignment')
DISPOSITION={'ACCEPTED':'PROOF_OF_STATED_UNSAT','REJECTED':'REFUTATION_OF_STATED_UNSAT','INCONCLUSIVE':'NEITHER_ESTABLISHED'}

def require(ok):
    if not ok:raise ValueError('incompatible CNF report contract')
def digest(raw):return hashlib.sha256(raw).hexdigest()
def matches(x,pattern):return type(x)is str and pattern.fullmatch(x)is not None
def closed(x,keys):
    require(type(x)is dict and all(type(k)is str for k in x) and set(x)==set(keys))
def integer(x,max_value):require(type(x)is int and 0<=x<=max_value)
def boolean(x):require(type(x)is bool)
def equal(a,b):
    if type(a)is not type(b):return False
    if type(a)is dict:return set(a)==set(b) and all(equal(a[k],b[k])for k in a)
    if type(a)is list:return len(a)==len(b) and all(equal(x,y)for x,y in zip(a,b))
    return a==b
def pairs(items):
    result={}
    for k,v in items:
        require(k not in result);result[k]=v
    return result
def bad_number(_):raise ValueError('noninteger or nonfinite JSON number')
def parse_integer(token):
    require(len(token)<=21 and re.fullmatch(r'0|-?[1-9][0-9]*',token)is not None)
    return int(token)
def strict_json(data):
    require(type(data)is bytes and 0<len(data)<=MAX_JSON)
    try:
        text=data.decode('utf-8')
        require(not text.startswith('\ufeff'))
        value=json.loads(text,object_pairs_hook=pairs,parse_int=parse_integer,parse_float=bad_number,parse_constant=bad_number)
        # Reject escaped lone surrogate even in an otherwise unused raw-report field.
        stack=[value]
        while stack:
            x=stack.pop()
            if type(x)is str:x.encode('utf-8')
            elif type(x)is dict:stack.extend(x.keys());stack.extend(x.values())
            elif type(x)is list:stack.extend(x)
        return value
    except (UnicodeError,ValueError,TypeError,RecursionError,OverflowError):
        raise ValueError('invalid bounded exact JSON')from None

def _pins(x):
    require(matches(x['claim_id'],CLAIM))
    require(all(matches(x[k],SHA)for k in PINS[1:]))

def _attribution(x,claim):
    closed(x,('speaker','actor','mode','certainty','scope','evidence'))
    require(matches(x['speaker'],ID)and matches(x['actor'],ID))
    require(x['mode']=='reported'and x['certainty']=='certain')
    sc=x['scope'];closed(sc,('id','speaker','dimension','target'))
    require(matches(sc['id'],ID)and matches(sc['speaker'],ID)and sc['dimension']=='run'and sc['target']==claim)
    e=x['evidence'];require(type(e)is list and len(e)==2)
    for v in e:
        closed(v,('id','speaker','url'))
        require(matches(v['id'],ID)and matches(v['speaker'],ID)and type(v['url'])is str)
        try:
            row.lex.atom(v['url']);row.lex.url(v['url'])
        except (ValueError,TypeError,UnicodeError,OverflowError):raise ValueError('invalid bound source URL')from None
    ids=[sc['id']]+[v['id']for v in e]
    require(len(set(ids))==3 and e[0]['url']!=e[1]['url'])

def _manifest(raw):
    obj=strict_json(raw)
    closed(obj,('profile','task','native_prior_sha256','native_schema_sha256','cases'))
    require(obj['profile']==BINDING and matches(obj['task'],ID))
    require(matches(obj['native_prior_sha256'],SHA)and matches(obj['native_schema_sha256'],SHA))
    cases=obj['cases'];require(type(cases)is list and 1<=len(cases)<=7)
    ids=[];urls=[]
    for c in cases:
        closed(c,(*PINS,'attribution'));_pins(c);a=c['attribution'];_attribution(a,c['claim_id'])
        ids.extend([a['scope']['id']]+[e['id']for e in a['evidence']]);urls.extend(e['url']for e in a['evidence'])
    require(len(set(ids))==len(ids)and len(set(urls))==len(urls))
    for k in PINS:require(len({c[k]for c in cases})==len(cases))
    return obj,digest(raw)

def _proof(x):
    if x is None:return
    closed(x,('conclusion_ref','empty_clause','steps_checked'))
    require(matches(x['conclusion_ref'],REF)and type(x['empty_clause'])is list and not x['empty_clause'])
    integer(x['steps_checked'],512)
def _witness(x):
    if x is None:return
    closed(x,('assignment','satisfied_clause_count'))
    a=x['assignment'];require(type(a)is dict and 1<=len(a)<=32)
    require(all(matches(k,VAR)and type(v)is bool for k,v in a.items()))
    integer(x['satisfied_clause_count'],64)

def _report(x,entry,answer=False):
    closed(x,(*FIELDS,'disposition')if answer else FIELDS)
    _pins(x);require(all(x[k]==entry[k]for k in PINS))
    kind=x['evidence_kind'];status=x['status'];why=x['reason']
    require(type(kind)is str and kind in ('resolution_proof','satisfying_assignment'))
    require(type(status)is str and status in DISPOSITION)
    require(why is None or (matches(why,REASON)and why!='null'))
    for k in BOOL:boolean(x[k])
    require(all(x[k]is False for k in FLAGS))
    integer(x['source_clause_count'],64);integer(x['literal_operations'],65536)
    proof=x['verified_proof'];witness=x['satisfying_assignment'];_proof(proof);_witness(witness)
    unsat=x['unsatisfiability_established'];sat=x['satisfiability_established']
    if status=='ACCEPTED':
        require(kind=='resolution_proof'and why is None and unsat and not sat and proof is not None and witness is None)
    elif status=='REJECTED':
        require(kind=='satisfying_assignment'and why is None and not unsat and sat and proof is None and witness is not None)
        require(witness['satisfied_clause_count']==x['source_clause_count'])
    else:require(why is not None and not unsat and not sat and proof is None and witness is None)
    expected=DISPOSITION[status]
    if answer:require(x['disposition']==expected)
    return {**{k:x[k]for k in FIELDS},'disposition':expected}

def _reports(manifest,reports,answer=False):
    require(type(reports)is list and len(reports)==len(manifest['cases']))
    return [_report(x,c,answer)for x,c in zip(reports,manifest['cases'])]
def _result(m,pin,reports,attrs=None):
    out={'profile':PROFILE,'manifest_sha256':pin,'task':m['task'],'contract_status':'VALID','attribution':'NOT_EVALUATED'if attrs is None else 'MATCH','reports':reports}
    if attrs is not None:out['attributions']=attrs
    return out
def _bound_attributions(m,attrs):
    require(type(attrs)is list and len(attrs)==len(m['cases']))
    for a,c in zip(attrs,m['cases']):
        _attribution(a,c['claim_id']);require(equal(a,c['attribution']))
    return attrs

def validate_reports(manifest,reports_json):
    m,pin=_manifest(manifest)
    return _result(m,pin,_reports(m,strict_json(reports_json)))
def validate_answer(manifest,answer_json):
    m,pin=_manifest(manifest);a=strict_json(answer_json)
    closed(a,('task','reports'));require(a['task']==m['task'])
    return _result(m,pin,_reports(m,a['reports'],True))
def validate_bound_json(manifest,envelope_json):
    m,pin=_manifest(manifest);obj=strict_json(envelope_json)
    closed(obj,('profile','manifest_sha256','task','entries'))
    require(obj['profile']==ENVELOPE and obj['manifest_sha256']==pin and obj['task']==m['task'])
    e=obj['entries'];require(type(e)is list and len(e)==len(m['cases']))
    for x in e:closed(x,('report','attribution'))
    reports=_reports(m,[x['report']for x in e])
    attrs=_bound_attributions(m,[x['attribution']for x in e])
    return _result(m,pin,reports,attrs)

def _scope_source(base,scope_id,evidence_ids):
    records={r['id']:r for r in base['records']}
    sc=records.get(scope_id);require(type(sc)is dict and sc['type']=='scope')
    sources=[]
    for k in evidence_ids:
        s=records.get(k);require(type(s)is dict and s['type']=='source')
        sources.append({k:s[k]for k in ('id','speaker','url')})
    return {k:sc[k]for k in ('id','speaker','dimension','target')},sources
def _prepare_native(m,prior,schema):
    _,_,codec,base,prior_pin=row._prior(prior)
    _,schema_pin=row._schema(schema)
    require(prior_pin==m['native_prior_sha256'] and schema_pin==m['native_schema_sha256'] and base['context']==m['task'])
    # Validate selected scope and evidence bindings before consuming the append.
    for c in m['cases']:
        a=c['attribution'];sc,es=_scope_source(base,a['scope']['id'],[v['id']for v in a['evidence']])
        require(equal(sc,a['scope'])and equal(es,a['evidence']))
    return codec,base
def _native_attr(base,claim):
    sc,es=_scope_source(base,claim['scope'],claim['evidence'])
    return {**{k:claim[k]for k in ('speaker','actor','mode','certainty')},'scope':sc,'evidence':es}
def _scalar(field,value):
    if field in INTS:
        require(matches(value,UINT));return int(value)
    if field in OBJECTS:
        if value=='null':return None
        parsed=strict_json(value.encode('utf-8'));require(type(parsed)is dict);return parsed
    if field=='reason'and value=='null':return None
    return value
def validate_native(manifest,prior,schema,wire):
    m,pin=_manifest(manifest);codec,base=_prepare_native(m,prior,schema)
    append=row.expand(prior,schema,wire)
    decoded=codec.decode_transcript(prior+'\n'+append)
    records=decoded['records'][len(base['records']):]
    require(len(records)==len(FIELDS)*len(m['cases']))
    reports=[];attrs=[]
    for i,c in enumerate(m['cases']):
        data={};a=None
        for field,r in zip(FIELDS,records[i*len(FIELDS):(i+1)*len(FIELDS)]):
            require(r['type']=='claim');d=r['statement']
            require(d['kind']=='fact'and d['predicate']==field)
            attr=_native_attr(base,r)
            require(equal(attr,c['attribution']))
            if a is None:a=attr
            value=d['subject']
            if field in BOOL:
                require('claim_id'in data and value==data['claim_id']and d['polarity']in ('affirm','deny'))
                data[field]=d['polarity']=='affirm'
            else:
                require(d['polarity']=='affirm');data[field]=_scalar(field,value)
        reports.append(data);attrs.append(a)
    return _result(m,pin,_reports(m,reports),_bound_attributions(m,attrs))

def _checked_result(m,pin,result):
    require(type(result)is dict)
    mode=result.get('attribution');require(type(mode)is str and mode in ('MATCH','NOT_EVALUATED'))
    keys=('profile','manifest_sha256','task','contract_status','attribution','reports')
    closed(result,(*keys,'attributions')if mode=='MATCH'else keys)
    require(result['profile']==PROFILE and result['manifest_sha256']==pin and result['task']==m['task']and result['contract_status']=='VALID')
    reports=_reports(m,result['reports'],True)
    attrs=_bound_attributions(m,result['attributions'])if mode=='MATCH'else None
    require(equal(result,_result(m,pin,reports,attrs)))
    return reports
def _recorded(raw,c):
    require(type(raw)is bytes and 0<len(raw)<=MAX_JSON)
    require(digest(raw)==c['report_sha256'])
    x=strict_json(raw)
    require(type(x)is dict and x.get('format')=='AXIOM-CNF-UNSAT-RESULT/0.1'and x.get('domain')=='total_boolean_assignments')
    require(all(k in x for k in FIELDS if k!='report_sha256'))
    data={k:x[k]for k in FIELDS if k!='report_sha256'};data['report_sha256']=digest(raw)
    return _report(data,c)
def compare_reports(manifest,validated_result,raw_reports):
    m,pin=_manifest(manifest);received=_checked_result(m,pin,validated_result)
    require(type(raw_reports)is dict and all(type(k)is str and type(v)is bytes for k,v in raw_reports.items()))
    require(set(raw_reports)<={c['claim_id']for c in m['cases']})
    cases=[]
    for c,r in zip(m['cases'],received):
        identifier=c['claim_id'];raw=raw_reports.get(identifier);status='UNAVAILABLE'
        if raw is not None:
            try:actual=_recorded(raw,c)
            except ValueError:pass
            else:status='MATCH'if equal(actual,r)else'MISMATCH'
        cases.append({'claim_id':identifier,'status':status})
    labels={x['status']for x in cases}
    overall='MISMATCH'if'MISMATCH'in labels else'UNAVAILABLE'if'UNAVAILABLE'in labels else'MATCH'
    return {'overall':overall,'cases':cases}
