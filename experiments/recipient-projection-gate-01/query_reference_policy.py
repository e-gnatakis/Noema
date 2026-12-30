"""Opt-in exact public query-reference projection check; purely lexical, no fetch."""
import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote_to_bytes
import projection_gate as gate

PROFILE = "NOEMA-RECIPIENT-QUERY-REFERENCE-CONTRACT/0.1"
RESULT = "NOEMA-RECIPIENT-QUERY-REFERENCE-CHECK/0.1"
PREFLIGHT = "NOEMA-RECIPIENT-QUERY-REFERENCE-PREFLIGHT/0.1"
QUERY_LIMIT = 1024
KEY = re.compile(r"[A-Za-z0-9._~-]{1,64}")
VALUE = re.compile(r"(?:[A-Za-z0-9._~-]|%[0-9A-Fa-f]{2})*")
# A conservative lexical reject list, not a secret detector. Never include secret-bearing URLs.
SENSITIVE_NAMES = {"token", "access_token", "id_token", "refresh_token", "api_key", "apikey", "password", "passwd", "secret", "signature", "sig", "auth", "authorization", "credential", "code", "key", "private_key", "client_secret", "client_token", "session", "session_id", "session_token", "jwt", "x_api_key"}

def url(value):
    if type(value) is not str:
        raise ValueError("QUERY_REFERENCE")
    if '?' not in value:
        return gate.discourse.lex.url(value)
    if value.count('?')!=1 or '#' in value or len(value.encode('utf-8'))>2048:
        raise ValueError("QUERY_REFERENCE")
    base,query=value.split('?',1)
    gate.discourse.lex.url(base)
    if not 1<=len(query)<=QUERY_LIMIT or not query.isascii():
        raise ValueError("QUERY_REFERENCE")
    keys=set()
    for component in query.split('&'):
        if component.count('=')!=1:
            raise ValueError("QUERY_REFERENCE")
        key,val=component.split('=',1)
        if KEY.fullmatch(key) is None or VALUE.fullmatch(val) is None or key.lower() in keys:
            raise ValueError("QUERY_REFERENCE")
        if key.lower().replace('-', '_').replace('.', '_') in SENSITIVE_NAMES or key.lower().startswith(('x-amz-','x-goog-')):
            raise ValueError("QUERY_REFERENCE")
        try: decoded=unquote_to_bytes(val).decode('utf-8','strict')
        except UnicodeDecodeError: raise ValueError("QUERY_REFERENCE") from None
        if any(unicodedata.category(c) in ("Cc","Cf","Cs") for c in decoded):
            raise ValueError("QUERY_REFERENCE")
        keys.add(key.lower())
    return value # preserve byte-spelling and order, never normalize or fetch

def projection(value):
    return gate._projection(value,url)

def preflight(contract_raw, expected_contract_sha256):
    """Check caller-pinned exact contract before requesting any recipient response."""
    result={"format":PREFLIGHT,"valid":False,"contract_pin_matched":False,"reason":None,
            "authorization_established":False,"producer_authenticated":False,"truth_verified":False}
    if type(expected_contract_sha256) is not str or gate.SHA.fullmatch(expected_contract_sha256) is None:
        return result|{"reason":"INVALID_EXPECTED_CONTRACT_PIN"}
    if type(contract_raw) is not bytes or not 0<len(contract_raw)<=gate.MAX_BYTES:
        return result|{"reason":"CONTRACT_SIZE"}
    if gate.sha(contract_raw)!=expected_contract_sha256:
        return result|{"reason":"CONTRACT_PIN_MISMATCH"}
    result['contract_pin_matched']=True
    try:
        contract=gate.strict(contract_raw)
        gate.closed(contract,{"profile","task_id","expected_projection"},"CONTRACT_SHAPE")
        gate.need(contract['profile']==PROFILE,'CONTRACT_PROFILE')
        gate.need(type(contract['task_id']) is str and gate.TASK.fullmatch(contract['task_id']),'TASK_ID')
        projection(contract['expected_projection'])
    except (ValueError,TypeError,UnicodeError,OverflowError,RecursionError):
        return result|{"reason":"INVALID_TRUSTED_CONTRACT"}
    # The bound reply envelope has a different byte/token cost than its contract.
    # Require that a compact exact reply can pass the actual shared input limits.
    try:
        expected_reply={"request":{"task_id":contract['task_id'],
                                   "contract_sha256":expected_contract_sha256},
                        "projection":contract['expected_projection']}
        reply_raw=json.dumps(expected_reply,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
        gate.strict(reply_raw)
    except (ValueError,TypeError,UnicodeError,OverflowError,RecursionError):
        return result|{"reason":"EXPECTED_REPLY_LIMIT"}
    return result|{"valid":True}

def check(reply_raw,contract_raw,expected_contract_sha256):
    """Opt-in distinct contract and result profiles; legacy unbound mode unavailable."""
    return gate._check(reply_raw,contract_raw,expected_contract_sha256,legacy=False,
                       contract_profile=PROFILE,result_profile=RESULT,validate_projection=projection)

RECEIPT = "NOEMA-BOUND-QUERY-REFERENCE-RECEIPT/0.1"
MAX_RECEIPT_BYTES = 4096

def make_receipt(reply_raw, contract_raw, expected_contract_sha256):
    result=check(reply_raw,contract_raw,expected_contract_sha256)
    if result['status']!='BOUND_MATCH':return None
    contract=gate.strict(contract_raw)
    evidence={"format":RECEIPT,"request":{"task_id":contract['task_id'],"contract_sha256":expected_contract_sha256},
              "reply_sha256":gate.sha(reply_raw),"gate_result":result}
    return (json.dumps(evidence,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()

def verify_receipt(receipt_raw,reply_raw,contract_raw,expected_contract_sha256):
    if type(receipt_raw) is not bytes or not 0<len(receipt_raw)<=MAX_RECEIPT_BYTES:return None
    expected=make_receipt(reply_raw,contract_raw,expected_contract_sha256)
    return expected if expected is not None and receipt_raw==expected else None

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('operation',choices=('preflight','check'))
    parser.add_argument('--contract',type=Path,required=True)
    parser.add_argument('--expected-contract-sha256',required=True)
    opt=parser.parse_args()
    try:
        with opt.contract.open('rb') as f:raw=f.read(gate.MAX_BYTES+1)
        result=preflight(raw,opt.expected_contract_sha256) if opt.operation=='preflight' else check(sys.stdin.buffer.read(gate.MAX_BYTES+1),raw,opt.expected_contract_sha256)
        print(json.dumps(result,sort_keys=True,separators=(',',':')))
        return 0 if result.get('valid') is True or result.get('status')=='BOUND_MATCH' else 2
    except OSError:
        print('Query reference check refused local input',file=sys.stderr)
        return 2
if __name__=='__main__':raise SystemExit(main())
