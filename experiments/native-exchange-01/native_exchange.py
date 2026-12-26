"""Explicit local native profile dispatch, recipient capability and lossless projection."""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

MAX_TRANSCRIPT=129*16385
MAX_CAPABILITIES=4096
MAX_RECEIPT=6*MAX_TRANSCRIPT+65536
CAPABILITIES='NOEMA-NATIVE-CAPABILITIES/0.1'
INSPECTION='NOEMA-NATIVE-INSPECTION/0.1'
EXCHANGE='NOEMA-NATIVE-EXCHANGE/0.1'
ACCEPT='NOEMA-NATIVE-ACCEPT/0.1'
PROFILES=tuple(f'NOEMA-DISCOURSE/0.{i}'for i in range(1,6))
ID=re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,63}')
HEADER=re.compile(r'\(hello ([A-Za-z0-9._/-]+) ')
class ExchangeError(ValueError):
    def __init__(self,code):
        super().__init__(code);self.code=code
def require(ok,code):
    if not ok:raise ExchangeError(code)

def _load(i,stem):
    path=Path(__file__).resolve().parents[1]/f'discourse-0{i}'/(stem+('_discourse.py'if i>1 else '.py'))
    spec=importlib.util.spec_from_file_location('_native_exchange_codec_'+str(i),path)
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod);return mod
CODECS={profile:_load(i,stem)for i,(profile,stem)in enumerate(zip(PROFILES,('discourse','quantity','event','stance','causal')),1)}
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical_digest(x):return digest(canonical(x).encode('ascii'))
def equal(a,b):
    if type(a)is not type(b):return False
    if type(a)is dict:return set(a)==set(b) and all(equal(a[k],b[k])for k in a)
    if type(a)is list:return len(a)==len(b) and all(equal(x,y)for x,y in zip(a,b))
    return a==b
def pairs(items):
    o={}
    for k,v in items:
        if k in o:raise ValueError('duplicate JSON name')
        o[k]=v
    return o
def invalid(_):raise ValueError('noninteger or nonfinite number')
def integer(x):
    if len(x)>17 or x=='-0':raise ValueError('number encoding')
    n=int(x)
    if not -(2**53-1)<=n<=2**53-1:raise ValueError('unsafe integer')
    return n
def strict(raw,limit,code):
    require(type(raw)is bytes and 0<len(raw)<=limit,code)
    try:
        text=raw.decode('utf-8')
        if text.startswith('\ufeff'):raise ValueError('BOM')
        obj=json.loads(text,object_pairs_hook=pairs,parse_constant=invalid,parse_float=invalid,parse_int=integer)
        stack=[obj]
        while stack:
            x=stack.pop()
            if type(x)is str:x.encode('utf-8')
            elif type(x)is dict:stack.extend(x.keys());stack.extend(x.values())
            elif type(x)is list:stack.extend(x)
        return obj
    except (ValueError,UnicodeError,TypeError,RecursionError,OverflowError):
        raise ExchangeError(code)from None

def _wire(raw):
    require(type(raw)is str and 0<len(raw)<=MAX_TRANSCRIPT,'BAD_NATIVE')
    try:b=raw.encode('utf-8')
    except UnicodeError:raise ExchangeError('BAD_NATIVE')from None
    require(len(b)<=MAX_TRANSCRIPT,'BAD_NATIVE')
    m=HEADER.match(raw);require(m is not None,'BAD_NATIVE')
    profile=m.group(1);require(profile in CODECS,'UNKNOWN_PROFILE')
    return b,profile

def inspect(raw):
    data,profile=_wire(raw);codec=CODECS[profile]
    try:
        normalized=codec.decode_transcript(raw);state=codec.inspect_transcript(raw)
        require(normalized['profile']==profile and state['profile']==profile and state['authorization_established']is False,'BAD_NATIVE')
        nd=canonical_digest(normalized);sd=canonical_digest(state)
    except (ValueError,TypeError,UnicodeError,RecursionError,OverflowError,KeyError):
        raise ExchangeError('BAD_NATIVE')from None
    return {'profile':INSPECTION,'native_profile':profile,'wire_sha256':digest(data),'normalized_sha256':nd,'state_sha256':sd,'normalized':normalized,'state':state,'authorization_established':False}

def _caps(raw):
    x=strict(raw,MAX_CAPABILITIES,'BAD_CAPABILITIES')
    require(type(x)is dict and set(x)=={'profile','recipient_id','supported_profiles'},'BAD_CAPABILITIES')
    require(x['profile']==CAPABILITIES and type(x['recipient_id'])is str and ID.fullmatch(x['recipient_id'])is not None,'BAD_CAPABILITIES')
    values=x['supported_profiles']
    require(type(values)is list and 1<=len(values)<=5,'BAD_CAPABILITIES')
    require(all(type(v)is str and v in PROFILES for v in values),'BAD_CAPABILITIES')
    require(len(set(values))==len(values),'BAD_CAPABILITIES')
    return x,digest(raw)

def prepare(raw,capabilities_bytes,target=None):
    source=inspect(raw);caps,pin=_caps(capabilities_bytes);sp=source['native_profile']
    choice=sp if target is None else target
    require(type(choice)is str and choice in PROFILES,'BAD_TARGET')
    require(choice in caps['supported_profiles'],'TARGET_NOT_DECLARED')
    si=PROFILES.index(sp);ti=PROFILES.index(choice)
    require(ti<=si,'UPGRADE_UNSUPPORTED')
    outgoing=raw
    if ti<si:
        try:
            for i in range(si,ti,-1):
                codec=CODECS[PROFILES[i]]
                outgoing=(codec.project_legacy if i==1 else codec.project_previous)(outgoing)
            restored=outgoing.replace('(hello '+choice+' ','(hello '+sp+' ',1)
            require(restored==raw,'LOSSY_PROJECTION')
            target_check=inspect(outgoing)
            require(target_check['native_profile']==choice and equal(target_check['normalized'],dict(source['normalized'],profile=choice))and equal(target_check['state'],dict(source['state'],profile=choice)),'LOSSY_PROJECTION')
        except (ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):
            raise ExchangeError('LOSSY_PROJECTION')from None
    else:target_check=source
    return {'profile':EXCHANGE,'recipient_id':caps['recipient_id'],'capabilities_sha256':pin,'source_profile':sp,'target_profile':choice,'operation':'unchanged'if ti==si else'lossless_projection','source_sha256':source['wire_sha256'],'outgoing_sha256':target_check['wire_sha256'],'outgoing_wire':outgoing,'normalized_sha256':target_check['normalized_sha256'],'state_sha256':target_check['state_sha256'],'authorization_established':False}

def accept(raw,capabilities_bytes):
    checked=inspect(raw);caps,pin=_caps(capabilities_bytes)
    require(checked['native_profile']in caps['supported_profiles'],'TARGET_NOT_DECLARED')
    return {**checked,'profile':ACCEPT,'recipient_id':caps['recipient_id'],'capabilities_sha256':pin}

def replay(raw,capabilities_bytes,target,receipt_bytes):
    expected=prepare(raw,capabilities_bytes,target)
    receipt=strict(receipt_bytes,MAX_RECEIPT,'RECEIPT_MISMATCH')
    require(equal(receipt,expected),'RECEIPT_MISMATCH')
    return expected
