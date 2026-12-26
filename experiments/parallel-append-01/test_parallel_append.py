"""Independent frozen packet and combined-ledger conformance."""
import copy,hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
import parallel_append as p
HERE=Path(__file__).parent
CASES=json.loads((HERE/'branch-author-cases.json').read_text())

def sha(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def materialize(x):
 if type(x)is dict:
  if set(x)=={'repeat','count'}:return x['repeat']*x['count']
  return {k:materialize(v)for k,v in x.items()}
 if type(x)is list:return [materialize(v)for v in x]
 return x

class BranchTests(unittest.TestCase):
 def test_frozen_independent_cases(self):
  for name,digest in [('SPECIFICATION.md','97e1e80ab1b403fc6877385e839f31c03765ec4cb43331181c6b4e4673fa3ea9'),('branch-author-cases.json','7edd2e84e5cc212f92a669d7ae74ca8907e64b88719eab58c23718c4966e8734'),('branch-author-note.txt','8a0cf1caaff696248d9fd205053a512f4c8d91f2ab5f7e97af6d90a8e20a0be7')]:self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),digest)
  good=bad=0
  for c in CASES:
   with self.subTest(case=c['name']):
    args=materialize(c['args']);old=copy.deepcopy(args);fn={'prepare':p.prepare,'merge':p.merge}[c['operation']];exp=c['expected']
    if 'error'in exp:
     with self.assertRaises(p.BranchError)as e:fn(**args)
     self.assertEqual(e.exception.code,exp['error']);self.assertEqual(str(e.exception),exp['error']);bad+=1
    else:
     result=fn(**args)
     if c['operation']=='prepare':self.assertEqual(result,exp['packet']);self.assertEqual(sha(result),exp['packet_sha256'])
     else:self.assertEqual(result,exp);self.assertEqual(sha(result['merged_wire']),result['merged_sha256']);self.assertFalse(result['authorization_established'])
     good+=1
    self.assertEqual(args,old)
  self.assertEqual((good,bad),(14,58))
 def test_joint_invalid_independent_packets_remain_valid(self):
  selected=[c for c in CASES if c['expected'].get('error')=='COMBINED_INVALID']
  self.assertGreaterEqual(len(selected),7)
  for c in selected:
   with self.subTest(case=c['name']):
    args=materialize(c['args']);prior=args['prior']
    for packet in args['packets']:
     x=json.loads(packet);self.assertEqual(p.prepare(prior,x[2],x[3],x[4]),packet)
    with self.assertRaises(p.BranchError)as e:p.merge(prior,args['packets'])
    self.assertEqual(e.exception.code,'COMBINED_INVALID')
 def test_python_non_json_types(self):
  c=CASES[0]['args'];prior=c['prior'];packet=p.prepare(**c)
  tests=[(p.prepare,(prior.encode(),'A','a',c['append']),'BAD_PRIOR'),(p.prepare,(prior,'A','a',c['append'].encode()),'BAD_PACKET'),(p.prepare,(prior,'A',b'a',c['append']),'BAD_PACKET'),(p.merge,(prior,(packet,)),'BAD_PACKET'),(p.merge,(prior,[packet.encode()]),'BAD_PACKET'),(p.merge,(prior,[[]]),'BAD_PACKET'),(p.merge,(prior,["["*12000]),'BAD_PACKET')]
  for fn,args,code in tests:
   with self.subTest(code=code,value=repr(args)[:90]),self.assertRaises(p.BranchError)as e:fn(*args)
   self.assertEqual(e.exception.code,code)
 def test_multi_condition_precedence(self):
  prior=CASES[0]['args']['prior']
  append='\n'.join('(scope x%d a group %s%d)'%(i,'x'*1000,i) for i in range(20))
  packet=p.prepare(prior,'large','a',append);malformed='x'*p.MAX_PACKET_BYTES
  self.assertGreater(len(packet.encode())+len(malformed),p.MAX_BUNDLE_BYTES)
  with self.assertRaises(p.BranchError)as e:p.merge(prior,[packet,malformed])
  self.assertEqual(e.exception.code,'BAD_PACKET')
  wrong=json.dumps([p.PROFILE,'0'*64,'huge','a','\\'*p.MAX_TRANSCRIPT],ensure_ascii=False,separators=(',',':'))
  self.assertLessEqual(len(wrong.encode()),p.MAX_PACKET_BYTES)
  self.assertGreater(len(packet.encode())+len(wrong.encode()),p.MAX_BUNDLE_BYTES)
  with self.assertRaises(p.BranchError)as e:p.merge(prior,[packet,wrong])
  self.assertEqual(e.exception.code,'PRIOR_MISMATCH')
  with self.assertRaises(p.BranchError)as e:p.merge(prior,[packet,packet])
  self.assertEqual(e.exception.code,'BRANCH_DUPLICATE')
 def test_cli_exact_bytes_order_and_fail_closed(self):
  cli=HERE/'parallel_cli.py';c=next(x for x in CASES if x['operation']=='merge'and 'error'not in x['expected']and len(x['args']['packets'])==2);prior=c['args']['prior'];packets=c['args']['packets'];exp=c['expected']
  def run(args,data=b''):return subprocess.run([sys.executable,str(cli),*args],input=data,capture_output=True,check=False)
  def reject(a,code):self.assertEqual(a.returncode,2);self.assertEqual(a.stdout,b'');self.assertEqual(a.stderr,(code+'\n').encode())
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);base=root/'prior.sx';base.write_bytes((prior+'\n').encode());paths=[]
   for i,packet in enumerate(packets):
    x=json.loads(packet);args=['prepare','--prior-file',str(base),'--branch-id',x[2],'--speaker',x[3]]
    a=run(args,(x[4]+'\n').encode());self.assertEqual(a.returncode,0);self.assertEqual(a.stdout,(packet+'\n').encode());self.assertEqual(a.stderr,b'');f=root/f'b{i}.json';f.write_bytes(a.stdout);paths.extend(['--packet-file',str(f)])
   args=['merge','--prior-file',str(base),*paths];a=run(args);self.assertEqual(a.returncode,0);self.assertEqual(json.loads(a.stdout),exp);self.assertEqual(a.stderr,b'')
   f=root/'b0.json'
   for data,code in [(b'\xff','BAD_PACKET'),(b'x'*(p.MAX_PACKET_BYTES+2),'LIMIT'),((packets[0]+'\n\n').encode(),'BAD_PACKET'),((packets[0]+' ').encode(),'BAD_PACKET')]:f.write_bytes(data);reject(run(args),code)
   f.unlink();reject(run(args),'BAD_PACKET')
   # Earlier semantic refusal takes precedence over a later missing file.
   x=json.loads(packets[0]);x[1]='0'*64;f.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')))
   later=root/'b1.json';later.unlink();reject(run(args),'PRIOR_MISMATCH')
   f.unlink()
   base.write_bytes(b'\xff');reject(run(args),'BAD_PACKET')
   base.write_bytes((prior+'\n\n').encode());reject(run(args),'BAD_PRIOR')
   base.write_bytes((prior+'\n').encode());reject(run(['prepare','--prior-file',str(base),'--branch-id','A','--speaker','a'],b'\xff'),'BAD_PACKET')
   reject(run(['prepare','--prior-file',str(base),'--branch-id','A','--speaker','a'],b'x'*(p.MAX_TRANSCRIPT+2)),'LIMIT')

if __name__=='__main__':unittest.main()
