"""Shortest verified existing CNF carrier, exact machine transport only."""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

_spec=importlib.util.spec_from_file_location('_carrier_report_contract',Path(__file__).resolve().parents[1]/'cnf-report-contract-01'/'report_contract.py')
contract=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=contract;_spec.loader.exec_module(contract)
CAP_PROFILE='NOEMA-CNF-CARRIER-CAPABILITIES/0.1'
DELIVERY_PROFILE='NOEMA-CNF-CARRIER-DELIVERY/0.1'
SELECTION_PROFILE='NOEMA-CNF-CARRIER-SELECTION/0.1'
ACCEPT_PROFILE='NOEMA-CNF-CARRIER-ACCEPT/0.1'
NAMED='NOEMA-CNF-BOUND-REPORTS/0.1'
ROW='NOEMA-ROW-BUNDLE/0.1'
CARRIERS=(NAMED,ROW)
REQUIRED={NAMED:('manifest',),ROW:('manifest','prior','schema')}
CONTEXT_LIMITS={'manifest':contract.MAX_JSON,'prior':contract.row.MAX_TRANSCRIPT,'schema':contract.row.MAX_SCHEMA_BYTES}
PAYLOAD_LIMITS={NAMED:contract.MAX_JSON,ROW:contract.row.MAX_BUNDLE_BYTES}
MAX_CAPABILITIES=4096
MAX_HEADER=16*1024
MAX_PACKAGE=6*1024*1024
ID=re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,63}')
SHA=re.compile(r'[0-9a-f]{64}')

class SelectorError(ValueError):
    def __init__(self,code):
        super().__init__(code);self.code=code
def require(ok,code):
    if not ok:raise SelectorError(code)
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')
def matches(x,pattern):return type(x)is str and pattern.fullmatch(x)is not None
def closed(x,keys,code):
    require(type(x)is dict and all(type(k)is str for k in x)and set(x)==set(keys),code)

def _capabilities(raw):
    require(type(raw)is bytes and 0<len(raw)<=MAX_CAPABILITIES,'BAD_CAPABILITIES')
    try:x=contract.strict_json(raw)
    except ValueError:raise SelectorError('BAD_CAPABILITIES')from None
    closed(x,('profile','recipient_id','supported_carriers','installed_contexts'),'BAD_CAPABILITIES')
    require(x['profile']==CAP_PROFILE and matches(x['recipient_id'],ID),'BAD_CAPABILITIES')
    carriers=x['supported_carriers']
    require(type(carriers)is list and 1<=len(carriers)<=2 and all(type(k)is str and k in CARRIERS for k in carriers),'BAD_CAPABILITIES')
    require(len(set(carriers))==len(carriers),'BAD_CAPABILITIES')
    installed=x['installed_contexts'];require(type(installed)is list and len(installed)<=3,'BAD_CAPABILITIES')
    kinds=set()
    for c in installed:
        closed(c,('kind','sha256'),'BAD_CAPABILITIES');k=c['kind']
        require(type(k)is str and k in CONTEXT_LIMITS and k not in kinds and matches(c['sha256'],SHA),'BAD_CAPABILITIES');kinds.add(k)
    return x,digest(raw)

def _cache(cap,cache):
    expected={x['kind']:x['sha256']for x in cap['installed_contexts']}
    require(type(cache)is dict and all(type(k)is str for k in cache)and set(cache)==set(expected),'BAD_CACHE')
    for k,v in cache.items():
        require(type(v)is bytes and len(v)<=CONTEXT_LIMITS[k] and digest(v)==expected[k],'BAD_CACHE')
    return cache

def _validated_candidates(manifest,prior,schema,row_wire,bound_json):
    try:
        native=contract.validate_native(manifest,prior,schema,row_wire)
        named=contract.validate_bound_json(manifest,bound_json)
        contexts={'manifest':manifest,'prior':prior.encode('utf-8'),'schema':schema.encode('utf-8')}
        payloads={ROW:row_wire.encode('utf-8'),NAMED:bound_json}
    except (ValueError,TypeError,UnicodeError,RecursionError,OverflowError,KeyError):
        raise SelectorError('INVALID_CANDIDATE')from None
    require(contract.equal(native,named),'SEMANTIC_MISMATCH')
    return contexts,payloads,digest(canonical(native))

def _pack(carrier,contexts,payload,cap,pin,cap_bytes,cache,semantic):
    desc=[];transfers=[]
    for kind in REQUIRED[carrier]:
        raw=contexts[kind];h=digest(raw);transfer=cache.get(kind)!=raw
        desc.append({'kind':kind,'sha256':h,'byte_count':len(raw),'transfer':transfer})
        if transfer:transfers.append(raw)
    header={'profile':DELIVERY_PROFILE,'recipient_id':cap['recipient_id'],'capabilities_sha256':pin,'carrier':carrier,'contexts':desc,'payload_sha256':digest(payload),'payload_bytes':len(payload),'semantic_result_sha256':semantic,'authorization_established':False}
    receipt=canonical(header)+b'\n';require(len(receipt)<=MAX_HEADER,'INVALID_CANDIDATE')
    missing=b''.join(transfers);delivery=receipt+missing+payload
    require(len(delivery)<=MAX_PACKAGE,'INVALID_CANDIDATE')
    entry={'carrier':carrier,'eligible':True,'capability_bytes':cap_bytes,'receipt_bytes':len(receipt),'context_bytes':len(missing),'payload_bytes':len(payload),'total_bytes':cap_bytes+len(delivery),'delivery_sha256':digest(delivery)}
    return entry,delivery

def select(manifest,prior,schema,row_wire,bound_json,capabilities,recipient_cache):
    return _select_verified(*_validated_candidates(manifest,prior,schema,row_wire,bound_json),capabilities,recipient_cache)

def _select_verified(contexts,payloads,semantic,capabilities,recipient_cache):
    cap,pin=_capabilities(capabilities);cache=_cache(cap,recipient_cache)
    entries=[];packages={}
    for carrier in CARRIERS:
        if carrier not in cap['supported_carriers']:
            entries.append({'carrier':carrier,'eligible':False,'reason':'NOT_DECLARED'})
        else:
            e,d=_pack(carrier,contexts,payloads[carrier],cap,pin,len(capabilities),cache,semantic);entries.append(e);packages[carrier]=d
    eligible=[e for e in entries if e['eligible']]
    require(bool(eligible),'NO_ELIGIBLE')
    winner=min(eligible,key=lambda x:x['total_bytes']);delivery=packages[winner['carrier']]
    result={'profile':SELECTION_PROFILE,'selected_carrier':winner['carrier'],'candidates':entries,'semantic_result_sha256':semantic,'delivery_sha256':winner['delivery_sha256'],'total_transmitted_bytes':winner['total_bytes'],'authorization_established':False}
    return result,delivery

def _header(delivery,cap,pin):
    code='BAD_DELIVERY'
    require(type(delivery)is bytes and 0<len(delivery)<=MAX_PACKAGE,code)
    pos=delivery.find(b'\n',0,MAX_HEADER)
    require(pos>=0,code)
    head=delivery[:pos];x=contract.strict_json(head)
    closed(x,('profile','recipient_id','capabilities_sha256','carrier','contexts','payload_sha256','payload_bytes','semantic_result_sha256','authorization_established'),code)
    require(canonical(x)==head,code)
    require(x['profile']==DELIVERY_PROFILE and x['recipient_id']==cap['recipient_id']and x['capabilities_sha256']==pin and x['authorization_established']is False,code)
    carrier=x['carrier'];require(type(carrier)is str and carrier in CARRIERS and carrier in cap['supported_carriers'],code)
    require(matches(x['payload_sha256'],SHA)and matches(x['semantic_result_sha256'],SHA),code)
    require(type(x['payload_bytes'])is int and 0<x['payload_bytes']<=PAYLOAD_LIMITS[carrier],code)
    context=x['contexts'];require(type(context)is list and len(context)==len(REQUIRED[carrier]),code)
    for c,k in zip(context,REQUIRED[carrier]):
        closed(c,('kind','sha256','byte_count','transfer'),code)
        require(c['kind']==k and matches(c['sha256'],SHA)and type(c['byte_count'])is int and 0<=c['byte_count']<=CONTEXT_LIMITS[k]and type(c['transfer'])is bool,code)
    return x,pos+1

def _receive(delivery,cap,pin,cache,cap_bytes):
    code='BAD_DELIVERY'
    header,cursor=_header(delivery,cap,pin);contexts={}
    for c in header['contexts']:
        k=c['kind'];n=c['byte_count'];h=c['sha256'];saved=cache.get(k);ready=saved is not None and digest(saved)==h
        require(c['transfer']is (not ready),code)
        if c['transfer']:
            require(cursor+n<=len(delivery),code);raw=delivery[cursor:cursor+n];cursor+=n
        else:raw=saved
        require(type(raw)is bytes and len(raw)==n and digest(raw)==h,code);contexts[k]=raw
    payload=delivery[cursor:]
    require(len(payload)==header['payload_bytes']and digest(payload)==header['payload_sha256'],code)
    carrier=header['carrier']
    if carrier==ROW:
        result=contract.validate_native(contexts['manifest'],contexts['prior'].decode('utf-8'),contexts['schema'].decode('utf-8'),payload.decode('utf-8'))
    else:result=contract.validate_bound_json(contexts['manifest'],payload)
    semantic=digest(canonical(result))
    require(semantic==header['semantic_result_sha256'],code)
    accepted={'profile':ACCEPT_PROFILE,'carrier':carrier,'capabilities_sha256':pin,'delivery_sha256':digest(delivery),'semantic_result_sha256':semantic,'total_transmitted_bytes':cap_bytes+len(delivery),'contract_result':result,'authorization_established':False}
    return accepted,contexts

def receive(delivery_bytes,capabilities,recipient_cache):
    cap,pin=_capabilities(capabilities);cache=_cache(cap,recipient_cache)
    try:return _receive(delivery_bytes,cap,pin,cache,len(capabilities))
    except (ValueError,TypeError,UnicodeError,OverflowError,RecursionError,KeyError):
        raise SelectorError('BAD_DELIVERY')from None
