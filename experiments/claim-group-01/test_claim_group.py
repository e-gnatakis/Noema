"""Frozen independent claim projection conformance and exact native invariants."""
import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
import claim_group as p
HERE=Path(__file__).parent
F=json.loads((HERE/'group-author-cases.json').read_text())

def sha(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def materialize(x):
 if type(x)is dict and set(x)=={'prefix','repeat','count','suffix'}:return x['prefix']+x['repeat']*x['count']+x['suffix']
 return x

class GroupTests(unittest.TestCase):
 def test_frozen_independent_cases(self):
  for name,digest in [('SPECIFICATION.md','9120ddcfe945911fd3e4c75dc9407429647d3bba2249b6ad6d779b788dc0d3a7'),('group-author-cases.json','60cf8eb015cad3995b1f1bdf28184465b2148a370584a1a971bbb6c55a76a5af'),('group-author-note.txt','2c41a1915cc37e9a7d80ff6f802d4431ee96ebdf291df651395a4024d88715a9')]:self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),digest)
  good=bad=0
  for c in F['cases']:
   with self.subTest(case=c['name']):
    prior=materialize(c['prior'])
    if c['valid']:
     a,b=c['append'],c['wire'];self.assertEqual(p.pack(prior,a),b);self.assertEqual(p.expand(prior,b),a);self.assertEqual(p.pack(prior,p.expand(prior,b)),b);self.assertEqual(p.expand(prior,p.pack(prior,a)),a)
     codec=p.p4 if 'NOEMA-DISCOURSE/0.4' in prior.split('\n')[0]else p.p5;full=prior+'\n'+a
     self.assertEqual(codec.decode_transcript(full),c['normalized']);self.assertEqual(codec.inspect_transcript(full),c['state'])
     self.assertEqual({k:sha(v)for k,v in [('prior',prior),('append',a),('wire',b),('combined',full)]},c['hashes']);good+=1
    else:
     self.assertEqual(c['expected_error'],'ValueError');op=c['operation'];raw=materialize(c['append'if op=='pack'else'wire']);fn=p.pack if op=='pack'else p.expand
     with self.assertRaises(ValueError):fn(prior,raw)
     bad+=1
  self.assertEqual((good,bad),(5,94))
 def test_unsupported_is_native_valid_not_silently_removed(self):
  selected=[c for c in F['cases']if 'native_combined_valid'in c];self.assertEqual(len(selected),21)
  for c in selected:
   with self.subTest(case=c['name']):
    prior=materialize(c['prior']);a=materialize(c['append']);codec=p.p4 if 'NOEMA-DISCOURSE/0.4'in prior.split('\n')[0]else p.p5
    if c['native_combined_valid']:codec.decode_transcript(prior+'\n'+a)
    else:
     with self.assertRaises(ValueError):codec.decode_transcript(prior+'\n'+a)
    with self.assertRaises(ValueError):p.pack(prior,a)
 def test_order_and_metadata_controls(self):
  prior=F['cases'][0]['prior'];rows=[]
  for i in range(40):
   scope='s1'if i%3 else's2';speaker='a'if i%4 else'b';actor='Lab'if i%5 else'Other';refs='e1 e2'if i%2 else'e2 e1';mode='observed'if i%7 else'reported';certainty='certain'if i%6 else'uncertain'
   rows.append(f'(claim z{i} {speaker} {actor} {mode} {scope} {certainty} (fact reading sensor {"affirm"if i%2 else"deny"}) (evidence {refs}))')
   append='\n'.join(rows);wire=p.pack(prior,append);self.assertEqual(p.expand(prior,wire),append)
  orig=F['cases'][0];for_bad=[(orig['prior'].encode(),orig['append']),(orig['prior'],orig['append'].encode()),(orig['prior'],None)]
  for a,b in for_bad:
   with self.assertRaises(ValueError):p.pack(a,b)
  with self.assertRaises(ValueError):p.expand(orig['prior'],orig['wire'].encode())
 def test_cli_byte_exact_and_fail_closed(self):
  c=F['cases'][0];cli=HERE/'claim_group_cli.py'
  def run(args,data):return subprocess.run([sys.executable,str(cli),*args],input=data,capture_output=True,check=False)
  def reject(a):self.assertEqual(a.returncode,2);self.assertEqual(a.stdout,b'');self.assertEqual(a.stderr,b'Invalid or incompatible claim group input\n')
  with tempfile.TemporaryDirectory()as d:
   path=Path(d)/'prior.sx';args=['--prior-file',str(path)];reject(run(['pack',*args],c['append'].encode()));path.write_bytes((c['prior']+'\n').encode())
   for delim in ('','\n'):
    a=run(['pack',*args],(c['append']+delim).encode());self.assertEqual(a.returncode,0);self.assertEqual(a.stdout,(c['wire']+'\n').encode());self.assertEqual(a.stderr,b'')
    b=run(['expand',*args],(c['wire']+delim).encode());self.assertEqual(b.returncode,0);self.assertEqual(b.stdout,(c['append']+'\n').encode());self.assertEqual(b.stderr,b'')
   for data in (b'\xff',(c['append']+'\n\n').encode(),b'x'*(p.MAX_TRANSCRIPT+2)):reject(run(['pack',*args],data))
   for data in (b'\xff',(c['wire']+'\n\n').encode(),c['wire'].replace(c['hashes']['prior'],'0'*64).encode(),b'x'*(p.MAX_GROUP_BYTES+2)):reject(run(['expand',*args],data))
   path.write_bytes(b'\xff');reject(run(['pack',*args],c['append'].encode()))

if __name__=='__main__':unittest.main()
