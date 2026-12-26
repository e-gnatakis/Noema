"""Independent frozen CNF report contract test vectors."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import report_contract as p

HERE=Path(__file__).parent
F=json.loads((HERE/'author-cases.json').read_text())
JSON_INPUTS={'manifest','reports','answer','bound_json'}
def encode(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n'
def at(x,path):
 for k in path:x=x[k]
 return x
def wirebytes(x):return x.encode('utf-8') if type(x)is str else x
def materialize(c):
 b=copy.deepcopy(F['base'])
 for e in c['edits']:
  n,op=e['input'],e['op'];v=b[n]
  if op in ('set','delete','swap'):
   tree=json.loads(v)if n in JSON_INPUTS else v;path=e['path']
   if op=='swap':
    a=at(tree,path);i,j=e['indices'];a[i],a[j]=a[j],a[i]
   elif path:
    a=at(tree,path[:-1]);k=path[-1]
    if op=='set':a[k]=copy.deepcopy(e['value'])
    else:del a[k]
   elif op=='set':tree=copy.deepcopy(e['value'])
   else:raise AssertionError('unsupported root delete')
   b[n]=encode(tree)if n in JSON_INPUTS else tree
  elif op=='replace':
   assert v.count(e['old'])>=e['occurrences'],c['name']
   b[n]=v.replace(e['old'],e['new'],e['occurrences'])
  elif op=='prepend':b[n]=e['text']+v
  elif op=='repeat':b[n]=e['text']*e['count']
  elif op=='hex':b[n]=bytes.fromhex(e['hex'])
  elif op=='exact':b[n]=copy.deepcopy(e['value'])
  else:raise AssertionError(op)
 for n in JSON_INPUTS:b[n]=wirebytes(b[n])
 b['raw_reports']={k:wirebytes(v)for k,v in b['raw_reports'].items()}
 return b
def evaluate(c,b):
 m=b['manifest'];k=c['entry']
 if k=='native':return p.validate_native(m,b['prior'],b['schema'],b['wire'])
 if k=='compare':return p.compare_reports(m,b['normalized_common'],b['raw_reports'])
 if k=='bound_json':return p.validate_bound_json(m,b[k])
 if k=='reports':return p.validate_reports(m,b[k])
 if k=='answer':return p.validate_answer(m,b[k])
 raise AssertionError(k)

class ContractTests(unittest.TestCase):
 def test_frozen_independent_cases(self):
  for name,expected in [('SPECIFICATION.md','7b48cf95f4317d703c84a7619c2f29588b4b4bfadb4c2dec4d59e23fbc090dd4'),('author-cases.json','fe0c6406fe5e16f94d5652d8980d59b92ffe98feeb5c2c689fbf11134a5ef4b1'),('author-note.txt','2c3583f14fccf5fb4a445724cdceddae6fcfc7e2a96b34477baad3a4f730db0b')]:self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),expected)
  ok=bad=0
  for c in F['cases']:
   with self.subTest(case=c['name']):
    b=materialize(c)
    if c['expected']=='ValueError':
     with self.assertRaises(ValueError):evaluate(c,b)
     bad+=1
    else:
     expected=F['base'][c['expected']]if type(c['expected'])is str else c['expected']
     a=evaluate(c,b);self.assertEqual(a,expected)
     if 'comparison'in c:self.assertEqual(p.compare_reports(b['manifest'],a,b['raw_reports']),c['comparison'])
     ok+=1
  self.assertEqual((ok,bad),(21,178))
 def test_actual_equal_carrier_projection(self):
  b=materialize({'edits':[]})
  a=p.validate_native(b['manifest'],b['prior'],b['schema'],b['wire']);j=p.validate_bound_json(b['manifest'],b['bound_json'])
  self.assertEqual(a,j);self.assertEqual(a['attribution'],'MATCH')
  legacy=p.validate_reports(b['manifest'],b['reports']);self.assertEqual(legacy['reports'],a['reports']);self.assertEqual(legacy['attribution'],'NOT_EVALUATED');self.assertNotIn('attributions',legacy)
 def test_cli_and_lazy_validation(self):
  b=materialize({'edits':[]})
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);m=root/'manifest';m.write_bytes(b['manifest']);prior=root/'prior';prior.write_bytes(b['prior'].encode()+b'\n');schema=root/'schema';schema.write_bytes(b['schema'].encode()+b'\n');cmd=[sys.executable,str(HERE/'report_cli.py')]
   def run(kind,raw,args=()):
    return subprocess.run(cmd+[kind,'--manifest-file',str(m),*args],input=raw,capture_output=True,timeout=5)
   for kind,raw,args in [('reports',b['reports'],()),('answer',b['answer'],()),('bound-json',b['bound_json'],()),('native',b['wire'].encode()+b'\n',('--prior-file',str(prior),'--schema-file',str(schema)))]:
    result=run(kind,raw,args);self.assertEqual(result.returncode,0,result.stderr);expected=F['base']['normalized_bound'if kind in ('native','bound-json')else 'normalized_common'];self.assertEqual(json.loads(result.stdout),expected)
   args=[]
   for k,v in b['raw_reports'].items():
    path=root/k;path.write_bytes(v);args.extend(['--report',k+'='+str(path)])
   result=run('reports',b['reports'],args);self.assertEqual(result.returncode,0);self.assertEqual(json.loads(result.stdout)['recorded_report_comparison']['overall'],'MATCH')
   (root/next(iter(b['raw_reports']))).write_bytes(b'wrong')
   result=run('reports',b['reports'],args);self.assertEqual(result.returncode,3);self.assertEqual(json.loads(result.stdout)['recorded_report_comparison']['overall'],'UNAVAILABLE')
   for raw in [b'\xff',b'{}',b' '*524289]:
    result=run('reports',raw);self.assertEqual(result.returncode,2);self.assertEqual(result.stdout,b'')
   def prior_first(args):
    with subprocess.Popen(cmd+args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)as proc:
     try:self.assertEqual(proc.wait(timeout=3),2);self.assertEqual(proc.stdout.read(),b'')
     finally:
      if proc.poll()is None:proc.kill()
   prior_first(['reports','--manifest-file',str(root/'missing')])
   prior_first(['native','--manifest-file',str(m),'--prior-file',str(root/'missing'),'--schema-file',str(schema)])
   schema.write_bytes(b'bad')
   prior_first(['native','--manifest-file',str(m),'--prior-file',str(prior),'--schema-file',str(schema)])
 def test_strict_api_types_and_schema_inventory(self):
  b=materialize({'edits':[]})
  for bad in [None,'{}',bytearray(b'{}'),[],{},memoryview(b'{}')]:
   with self.assertRaises(ValueError):p.validate_reports(bad,b['reports'])
   with self.assertRaises(ValueError):p.validate_reports(b['manifest'],bad)
   with self.assertRaises(ValueError):p.validate_answer(b['manifest'],bad)
   with self.assertRaises(ValueError):p.validate_bound_json(b['manifest'],bad)
   with self.assertRaises(ValueError):p.validate_native(b['manifest'],b['prior'],b['schema'],bad)
  r=p.validate_reports(b['manifest'],b['reports'])
  for bad in [None,[],{'unknown':b'{}'},{next(iter(b['raw_reports'])):'not bytes'}]:
   with self.assertRaises(ValueError):p.compare_reports(b['manifest'],r,bad)
  self.assertEqual(p.compare_reports(b['manifest'],r,{})['overall'],'UNAVAILABLE')
  spec=json.loads((HERE/'report-fields.schema.json').read_text())
  self.assertEqual(spec['$schema'],'https://json-schema.org/draft/2020-12/schema')
  defs=spec['$defs'];self.assertEqual(set(defs['report']['required']),set(p.FIELDS));self.assertEqual(set(defs['receivingReport']['required']),set(p.FIELDS)|{'disposition'})
  self.assertFalse(defs['report']['additionalProperties']);self.assertFalse(defs['boundEnvelope']['additionalProperties'])
 def test_native_embedded_null_is_not_object(self):
  b=materialize({'edits':[]})
  replacements=[(' + null + 4 + 12',' + " null " + 4 + 12'),(' + - + null + "{',' + - + " null " + "{')]
  for old,new in replacements:
   with self.subTest(field=old):
    self.assertEqual(b['wire'].count(old),1)
    w=b['wire'].replace(old,new,1)
    # Lexically canonical row wire remains valid; the typed report contract must reject alternate embedded null.
    self.assertTrue(p.row.expand(b['prior'],b['schema'],w))
    with self.assertRaises(ValueError):p.validate_native(b['manifest'],b['prior'],b['schema'],w)
if __name__=='__main__':unittest.main()
