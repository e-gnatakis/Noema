"""Frozen independent typed-row pack/expand conformance."""
import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
import row_schema as p
HERE=Path(__file__).parent
F=json.loads((HERE/'row-author-cases.json').read_text())

def sha(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def materialize(x):
 if type(x)is dict and set(x)=={'prefix','repeat','count','suffix'}:return x['prefix']+x['repeat']*x['count']+x['suffix']
 return x

class RowTests(unittest.TestCase):
 def test_frozen_independent_cases(self):
  for name,digest in [('SPECIFICATION.md','8e5eb8312f88b4303f9f3fa93505eb97e43c9249fa666b53f45ee1f052ace832'),('row-author-cases.json','ddfa139c961ab9040345344ce367bdf9f019e66c199660b407eaed32bf440f77'),('row-author-note.txt','ca1490062965e4b55c86f68c4557982ca04c772f00707cd3df22c806d663bb40')]:self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),digest)
  good=bad=0
  for c in F['cases']:
   with self.subTest(case=c['name']):
    prior=materialize(c['prior']);schema=materialize(c['schema'])
    if c['valid']:
     a,b=c['append'],c['wire'];self.assertEqual(p.pack(prior,schema,a),b);self.assertEqual(p.expand(prior,schema,b),a);self.assertEqual(p.pack(prior,schema,p.expand(prior,schema,b)),b);self.assertEqual(p.expand(prior,schema,p.pack(prior,schema,a)),a)
     codec=p.p4 if 'NOEMA-DISCOURSE/0.4'in prior.split('\n')[0]else p.p5;full=prior+'\n'+a
     self.assertEqual(codec.decode_transcript(full),c['normalized']);self.assertEqual(codec.inspect_transcript(full),c['state']);self.assertEqual({k:sha(v)for k,v in [('prior',prior),('schema',schema),('append',a),('wire',b),('combined',full)]},c['hashes']);good+=1
    else:
     self.assertEqual(c['expected_error'],'ValueError');op=c['operation'];raw=materialize(c['append'if op=='pack'else'wire']);fn=p.pack if op=='pack'else p.expand
     with self.assertRaises(ValueError):fn(prior,schema,raw)
     bad+=1
  self.assertEqual((good,bad),(7,100))
 def test_native_reference_independently_valid_or_invalid(self):
  cases=[c for c in F['cases']if 'native_combined_valid'in c];self.assertEqual(len(cases),47)
  for c in cases:
   with self.subTest(case=c['name']):
    prior=materialize(c['prior']);a=materialize(c['append']);s=materialize(c['schema']);codec=p.p4 if 'NOEMA-DISCOURSE/0.4'in prior.split('\n')[0]else p.p5
    if c['native_combined_valid']:codec.decode_transcript(prior+'\n'+a)
    else:
     with self.assertRaises(ValueError):codec.decode_transcript(prior+'\n'+a)
    with self.assertRaises(ValueError):p.pack(prior,s,a)
 def test_explicit_reuse_and_order_roundtrip(self):
  prior=F['cases'][0]['prior'];schema='(rs NOEMA-ROW-SCHEMA/0.1)\n(t T (f reading (v 1) (v 2)) (f checked (v 1) (v 3)))';rows=[]
  for i in range(1,31):
   scope='s1'if i%2 else's2';speaker='a'if i%3 else'b';refs='e2 e1'if i%4 else'e1 e2';k=i*2;v='sensor'+str(i)
   rows.extend([f'(claim x{k} {speaker} Lab observed {scope} certain (fact reading {v} affirm) (evidence {refs}))',f'(claim x{k+1} {speaker} Lab observed {scope} certain (fact checked {v} deny) (evidence {refs}))'])
   a='\n'.join(rows);wire=p.pack(prior,schema,a);self.assertEqual(p.expand(prior,schema,wire),a)
  # Same type but different actual subject: no implicit repeated slot override.
  bad='\n'.join([rows[0],rows[1].replace('sensor1','different')])
  with self.assertRaises(ValueError):p.pack(prior,schema,bad)
  for x in (schema.encode(),None,1):
   with self.assertRaises(ValueError):p.pack(prior,x,'\n'.join(rows[:2]))
 def test_cli_byte_exact_and_fail_closed(self):
  c=F['cases'][0];cli=HERE/'row_cli.py'
  def run(args,data):return subprocess.run([sys.executable,str(cli),*args],input=data,capture_output=True,check=False)
  def reject(a):self.assertEqual(a.returncode,2);self.assertEqual(a.stdout,b'');self.assertEqual(a.stderr,b'Invalid or incompatible row schema input\n')
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);prior=root/'prior.sx';schema=root/'schema.sx';args=['--prior-file',str(prior),'--schema-file',str(schema)];reject(run(['pack',*args],c['append'].encode()));prior.write_bytes((c['prior']+'\n').encode());schema.write_bytes((c['schema']+'\n').encode())
   for delim in ('','\n'):
    a=run(['pack',*args],(c['append']+delim).encode());self.assertEqual(a.returncode,0);self.assertEqual(a.stdout,(c['wire']+'\n').encode());self.assertEqual(a.stderr,b'')
    b=run(['expand',*args],(c['wire']+delim).encode());self.assertEqual(b.returncode,0);self.assertEqual(b.stdout,(c['append']+'\n').encode());self.assertEqual(b.stderr,b'')
   for raw in (b'\xff',(c['append']+'\n\n').encode(),b'x'*(p.MAX_TRANSCRIPT+2)):reject(run(['pack',*args],raw))
   for raw in (b'\xff',(c['wire']+'\n\n').encode(),c['wire'].replace(c['hashes']['schema'],'0'*64).encode(),b'x'*(p.MAX_BUNDLE_BYTES+2)):reject(run(['expand',*args],raw))
   schema.write_bytes(b'\xff');reject(run(['pack',*args],c['append'].encode()));schema.write_bytes(b'x'*(p.MAX_SCHEMA_BYTES+2));reject(run(['pack',*args],c['append'].encode()))

if __name__=='__main__':unittest.main()
