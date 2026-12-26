"""Capture exact Python branch outcomes before independent Node implementation."""
import hashlib,json
from pathlib import Path
import parallel_append as p
HERE=Path(__file__).parent

def materialize(x):
 if type(x)is dict:
  if set(x)=={'repeat','count'}:return x['repeat']*x['count']
  if set(x)=={'canonical_json'}:return json.dumps(materialize(x['canonical_json']),ensure_ascii=False,separators=(',',':'))
  return {k:materialize(v)for k,v in x.items()}
 if type(x)is list:return [materialize(v)for v in x]
 return x

def result(c):
 try:
  v={'prepare':p.prepare,'merge':p.merge}[c['operation']](**materialize(c['args']))
  return {'value':v}
 except p.BranchError as e:return {'error':e.code}

def freeze():
 raw=(HERE/'branch-author-cases.json').read_bytes();cases=json.loads(raw);out=[]
 for c in cases:
  got=result(c);exp=c['expected'];want={'error':exp['error']}if 'error'in exp else {'value':exp['packet']if c['operation']=='prepare'else exp};assert got==want
  out.append({'name':c['name'],'python_result':got})
 prior=cases[0]['args']['prior'];append='\n'.join('(scope x%d a group %s%d)'%(i,'x'*1000,i)for i in range(20));packet=p.prepare(prior,'large','a',append)
 extra=[{'name':'cumulative_malformed_precedence','operation':'merge','args':{'prior':prior,'packets':[packet,{'repeat':'x','count':p.MAX_PACKET_BYTES}]}},
        {'name':'cumulative_wrong_digest_precedence','operation':'merge','args':{'prior':prior,'packets':[packet,{'canonical_json':[p.PROFILE,'0'*64,'huge','a',{'repeat':'\\','count':p.MAX_TRANSCRIPT}]}]}},
        {'name':'same_packet_duplicate','operation':'merge','args':{'prior':prior,'packets':[packet,packet]}}]
 for c,code in zip(extra,('BAD_PACKET','PRIOR_MISMATCH','BRANCH_DUPLICATE')):
  got=result(c);assert got=={'error':code};c['python_result']=got
 return {'python_commit':'9755ee702c89faea305988db9e76655188e4a6eb','author_cases_sha256':hashlib.sha256(raw).hexdigest(),'python_source_sha256':hashlib.sha256((HERE/'parallel_append.py').read_bytes()).hexdigest(),'python_cli_sha256':hashlib.sha256((HERE/'parallel_cli.py').read_bytes()).hexdigest(),'cases':out,'extra_cases':extra}
if __name__=='__main__':print(json.dumps(freeze(),ensure_ascii=True,indent=2))
