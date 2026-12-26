"""Independent frozen native exchange capability/receipt conformance."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import native_exchange as p

HERE=Path(__file__).parent
F=json.loads((HERE/'author-cases.json').read_text())
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'))
def materialize(c):
 b=F['base'];v={'wire':b['wires'][c['wire']],'capability':b['capabilities'][c['capability']],'target':c['target'],'receipt':b['receipts'][c['receipt']]if 'receipt'in c else None};preserve=set()
 for e in c['edits']:
  n,op=e['input'],e['op'];x=v[n]
  if op in ('set','delete'):
   obj=json.loads(x);a=obj
   for k in e['path'][:-1]:a=a[k]
   k=e['path'][-1]
   if op=='set':a[k]=copy.deepcopy(e['value'])
   else:del a[k]
   v[n]=canonical(obj)
  elif op=='replace':
   assert x.count(e['old'])>=e['count'];v[n]=x.replace(e['old'],e['new'],e['count'])
  elif op=='prepend':v[n]=e['text']+x
  elif op=='append':v[n]=x+e['text']
  elif op=='repeat':v[n]=e['text']*e['count']
  elif op=='hex':v[n]=bytes.fromhex(e['hex'])
  elif op=='exact':v[n]=copy.deepcopy(e['value'])
  elif op=='api_value':v[n]=copy.deepcopy(e['value']);preserve.add(n)
  elif op=='api_str':preserve.add(n)
  elif op=='api_bytes':v[n]=x.encode('utf-8');preserve.add(n)
  elif op=='api_bytearray':v[n]=bytearray(x.encode('utf-8'));preserve.add(n)
  else:raise AssertionError(op)
 for n in ('capability','receipt'):
  if n not in preserve and type(v[n])is str:v[n]=v[n].encode('utf-8')
 return v
def expected(c):
 v=c['expected'];return F['base'][v['ref']][v['key']]if type(v)is dict and set(v)=={'ref','key'}else v
def invoke(c,v):
 w,cap,target,receipt=(v[k]for k in ('wire','capability','target','receipt'))
 if c['operation']=='inspect':return p.inspect(w)
 if c['operation']=='accept':return p.accept(w,cap)
 if c['operation']=='prepare':return p.prepare(w,cap,target)
 if c['operation']=='replay':return p.replay(w,cap,target,receipt)
 raise AssertionError(c['operation'])

class ExchangeTests(unittest.TestCase):
 def test_frozen_independent_cases(self):
  for name,h in [('SPECIFICATION.md','8f1af52d94f0ddcaae354ebe1a36a70c96f31eb44fabae4ccbc1a560610d1331'),('author-cases.json','fe19b05f67b2c4287d358704e6f40b2fdfac2d7ff972140f10f76d3f041eebc0'),('author-note.txt','3cdfa87efd72cba88e386f5c763fee4f0f348ad88727692e187641f60486d1d7')]:self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),h)
  ok=bad=0
  for c in F['cases']:
   with self.subTest(case=c['name']):
    v=materialize(c)
    if c.get('cli_only'):
     result=subprocess.run([sys.executable,str(HERE/'native_exchange_cli.py'),'inspect'],input=v['wire'],capture_output=True,timeout=5);self.assertEqual(result.returncode,2);self.assertEqual(result.stdout,b'');self.assertEqual(result.stderr.decode().strip(),c['error']);bad+=1
    elif 'error'in c:
     with self.assertRaises(p.ExchangeError)as e:invoke(c,v)
     self.assertEqual(e.exception.code,c['error']);bad+=1
    else:self.assertEqual(canonical(invoke(c,v)),canonical(expected(c)));ok+=1
  self.assertEqual((ok,bad),(95,158))
 def test_actual_python_to_node_explicit_projection(self):
  source=F['base']['wires']['legacy5'];cap=F['base']['capabilities']['only3'].encode();target='NOEMA-DISCOURSE/0.3'
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);caps=root/'cap';caps.write_bytes(cap);receipt=root/'receipt';cmd=[sys.executable,str(HERE/'native_exchange_cli.py')]
   q=subprocess.run(cmd+['prepare','--capabilities-file',str(caps),'--target-profile',target],input=source.encode()+b'\n',capture_output=True,timeout=5);self.assertEqual(q.returncode,0,q.stderr);receipt.write_bytes(q.stdout);r=json.loads(q.stdout);o=r['outgoing_wire'];self.assertEqual(o,source.replace('NOEMA-DISCOURSE/0.5','NOEMA-DISCOURSE/0.3',1))
   js=subprocess.run(['node',str(HERE/'native_exchange_receiver.mjs'),'accept','--capabilities-file',str(caps)],input=o.encode()+b'\n',capture_output=True,timeout=5);self.assertEqual(js.returncode,0,js.stderr);self.assertEqual(json.loads(js.stdout),p.accept(o,cap))
   replay=subprocess.run(cmd+['replay','--capabilities-file',str(caps),'--target-profile',target,'--receipt-file',str(receipt)],input=source.encode(),capture_output=True,timeout=5);self.assertEqual(replay.returncode,0,replay.stderr);self.assertEqual(replay.stdout,q.stdout)
   implicit=subprocess.run(cmd+['prepare','--capabilities-file',str(caps)],input=source.encode(),capture_output=True,timeout=5);self.assertEqual(implicit.returncode,2);self.assertEqual(implicit.stderr.strip(),b'TARGET_NOT_DECLARED');self.assertEqual(implicit.stdout,b'')
 def test_cli_selected_files_and_precedence(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);missing=root/'missing';caps=root/'cap';cap=F['base']['capabilities']['only3'].encode();caps.write_bytes(cap)
   py=[sys.executable,str(HERE/'native_exchange_cli.py')];js=['node',str(HERE/'native_exchange_receiver.mjs')]
   def fail(cmd,raw,code):
    result=subprocess.run(cmd,input=raw,capture_output=True,timeout=5);self.assertEqual(result.returncode,2,result.stderr);self.assertEqual(result.stdout,b'');self.assertEqual(result.stderr.decode().strip(),code)
   raw=F['base']['wires']['legacy5'].encode()
   for cmd in (py,js):
    fail(cmd+['accept','--capabilities-file',str(missing)],b'invalid','BAD_NATIVE')
    fail(cmd+['accept','--capabilities-file',str(missing)],raw,'BAD_CAPABILITIES')
    fail(cmd+['accept','--capabilities-file',str(caps)],raw,'TARGET_NOT_DECLARED')
   rich=F['base']['wires']['rich5'].encode()
   fail(py+['replay','--capabilities-file',str(caps),'--target-profile','NOEMA-DISCOURSE/0.3','--receipt-file',str(missing)],rich,'LOSSY_PROJECTION')
   fail(py+['replay','--capabilities-file',str(caps),'--target-profile','NOEMA-DISCOURSE/0.3','--receipt-file',str(missing)],raw,'RECEIPT_MISMATCH')
   r=p.prepare(raw.decode(),cap,'NOEMA-DISCOURSE/0.3');receipt=root/'receipt';receipt.write_bytes(canonical(r).encode());caps.write_bytes(cap+b'\n')
   fail(py+['replay','--capabilities-file',str(caps),'--target-profile','NOEMA-DISCOURSE/0.3','--receipt-file',str(receipt)],raw,'RECEIPT_MISMATCH')
if __name__=='__main__':unittest.main()
