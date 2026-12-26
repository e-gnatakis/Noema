"""Frozen independent conformance and separate compatibility/transport controls."""
import copy,hashlib,json,random,subprocess,sys,tempfile,unittest
from pathlib import Path
import guard as full
import guard_projection as p
HERE=Path(__file__).parent
CASES=json.loads((HERE/'projection-author-cases.json').read_text())

def sha(raw):return hashlib.sha256(raw.encode()).hexdigest()
def compact(value):return json.dumps(value,ensure_ascii=True,separators=(',',':'))

class ProjectionTests(unittest.TestCase):
 def test_frozen_independent_cases(self):
  self.assertEqual(hashlib.sha256((HERE/'DECISION-PROJECTION-SPEC.md').read_bytes()).hexdigest(),'488cb5008a7837cfb992dd5d734dc7a6f81ebefd9663dd405e78ab931062437b')
  self.assertEqual(hashlib.sha256((HERE/'projection-author-cases.json').read_bytes()).hexdigest(),'d633b422c95fe95ed0f0b7d094ba32fd62edaf549b83bce2214d391f68d8fbf2')
  self.assertEqual(hashlib.sha256((HERE/'projection-author-note.txt').read_bytes()).hexdigest(),'2042f9b700c587371541f5ce6836be9d8348b8ce5b8d3b3e0d84228bdb2448be')
  good=bad=0
  for c in CASES:
   with self.subTest(case=c['name']):
    op=c['operation'];fn={'project':p.project,'apply':p.apply,'replay':p.replay}[op]
    args=(c['transcript'],)if op=='project'else(c['transcript'],c['wire'])if op=='replay'else(c['expected_digest'],copy.deepcopy(c['known_raw_states']),c['wire'])
    old=copy.deepcopy(args)
    if 'error'in c:
     self.assertEqual(c['error'],'ValueError')
     with self.assertRaises(ValueError):fn(*args)
     bad+=1
    else:self.assertEqual(fn(*args),c['expected']);good+=1
    self.assertEqual(args,old)
  self.assertEqual((good,bad),(31,73))
 def test_legacy_full_guard_vectors_unchanged(self):
  f=json.loads((HERE/'guard-vectors.json').read_text());good=bad=0
  for c in f['cases']:
   with self.subTest(case=c['name']):
    wire=c['transcript']
    if not c['valid']:
     with self.assertRaises(ValueError):p.project(wire)
     bad+=1;continue
    old=full.evaluate(wire);v=p.project(wire);a=p.apply(sha(wire),old['raw_dependency_states'],v);b=p.replay(wire,v)
    self.assertEqual(a,b);self.assertEqual(a['guarded_states'],{k:x['guarded_state']for k,x in old['decisions'].items()});self.assertEqual(a['policy_satisfied'],{k:x['policy_satisfied']for k,x in old['decisions'].items()});self.assertFalse(a['authorization_established']);self.assertEqual(full.evaluate(wire),old);good+=1
  self.assertEqual((good,bad),(28,20))
 def test_non_json_python_boundary_and_projection_size(self):
  dg='a'*64;valid=compact([p.PROFILE,dg,[]]);raw=CASES[0]['transcript']
  for args in [(dg,{1:'met'},valid),(dg,{b'd':'met'},valid),(dg,{'d':b'met'},valid),(dg,{None:'met'},valid),(dg,{},valid.encode()),(dg.encode(),{},valid),(dg,{},'['*8999), (dg,{},' '*9001),(dg,{},'\udfff')]:
   with self.subTest(args=repr(args)[:100]),self.assertRaises(ValueError):p.apply(*args)
  for val in (raw.encode(),None,1,'\udfff'):
   with self.assertRaises(ValueError):p.project(val)
   with self.assertRaises(ValueError):p.replay(val,valid)
  with self.assertRaises(ValueError):p.replay(raw,p.project(raw).encode())
 def test_random_raw_map_projection_label_property(self):
  rng=random.Random(741);dg='a'*64
  for _ in range(100):
   raw={f'd{i}':rng.choice(('met','unmet','unknown'))for i in range(rng.randrange(129))};old=dict(raw);blocked=sorted(k for k,v in raw.items()if v=='met'and rng.choice((True,False)));wire=compact([p.PROFILE,dg,blocked]);out=p.apply(dg,raw,wire)
   expected={k:'blocked_live_conflict'if k in blocked else v for k,v in raw.items()};self.assertEqual(out['guarded_states'],expected);self.assertEqual(out['policy_satisfied'],{k:v=='met'for k,v in expected.items()});self.assertEqual(raw,old);self.assertFalse(out['authorization_established'])
 def test_cli_transport_and_fail_closed(self):
  cli=HERE/'guard_projection_cli.py';raw=next(c['transcript']for c in CASES if c['name']=='one-block-raw-mixed-project');v=p.project(raw)
  def run(args,data):return subprocess.run([sys.executable,str(cli),*args],input=data,capture_output=True,check=False)
  def reject(a):self.assertEqual(a.returncode,2);self.assertEqual(a.stdout,b'');self.assertEqual(a.stderr,b'Invalid or incompatible dependency guard projection input\n')
  for ending in ('','\n'):
   a=run(['project'],(raw+ending).encode());self.assertEqual(a.returncode,0);self.assertEqual(a.stdout,(v+'\n').encode());self.assertEqual(a.stderr,b'')
  for data in (b'\xff',b'x'*(full.MAX_TRANSCRIPT+2),(raw+'\n\n').encode()):reject(run(['project'],data))
  with tempfile.TemporaryDirectory()as d:
   f=Path(d)/'projection.json';args=['replay','--projection-file',str(f)]
   reject(run(args,raw.encode()))
   for ending in ('','\n'):
    f.write_bytes((v+ending).encode());a=run(args,(raw+'\n').encode());self.assertEqual(a.returncode,0);self.assertEqual(json.loads(a.stdout),p.replay(raw,v));self.assertEqual(a.stderr,b'')
   for data in (b'\xff',b'x'*9002,(v+'\n\n').encode(),(v+' ').encode(),compact([p.PROFILE,sha(raw),[]]).encode()):
    f.write_bytes(data);reject(run(args,raw.encode()))

if __name__=='__main__':unittest.main()
