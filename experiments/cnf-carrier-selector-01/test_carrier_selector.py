"""Independent frozen exact shortest verified carrier tests."""
import copy,json,hashlib,subprocess,sys,tempfile,unittest
from pathlib import Path
import carrier_selector as p
HERE=Path(__file__).parent
F=json.loads((HERE/'author-cases.json').read_text())
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'))
def byte(x):return x.encode('utf-8')if type(x)is str else x
def edit_tree(obj,e):
 path=e['path'];op=e['op'];a=obj
 if op=='swap':
  for k in path:a=a[k]
  i,j=e['indices'];a[i],a[j]=a[j],a[i]
 else:
  for k in path[:-1]:a=a[k]
  if op=='set':a[path[-1]]=copy.deepcopy(e['value'])
  else:del a[path[-1]]
 return obj
def edit_text(v,e):
 op=e['op']
 if op=='replace':
  assert v.count(e['old'])>=e['count'];return v.replace(e['old'],e['new'],e['count'])
 if op=='prepend':return e['text']+v
 if op=='append':return v+e['text']
 if op=='exact':return copy.deepcopy(e['value'])
 if op=='repeat':return e['text']*e['count']
 if op=='truncate':return v[:-e['count']]
 if op=='hex':return bytes.fromhex(e['hex'])
 raise AssertionError(op)
def materialize(c):
 s=copy.deepcopy(F['scenarios'][c['scenario']]);d=copy.deepcopy(F['datasets'][s['dataset']]);exp=F['expectations'][c['scenario']]
 b={**d,'capabilities':s['capabilities'],'cache':s['cache']}
 if c['operation']=='receive':b['delivery']=exp['packages'][c['carrier']]['delivery']
 preserve=set()
 for e in c['edits']:
  n,op=e['input'],e['op']
  if n in ('header','header_line','body'):
   header,tail=b['delivery'].split('\n',1)
   if n=='header':header=canonical(edit_tree(json.loads(header),e))
   elif n=='header_line':
    if op=='reverse_keys':
     obj=json.loads(header);head=json.dumps({k:obj[k]for k in reversed(list(obj))},ensure_ascii=True,separators=(',',':'))+'\n'
    else:head=edit_text(header+'\n',e)
    b['delivery']=head+tail;continue
   else:tail=edit_text(tail,e)
   b['delivery']=header+'\n'+tail;continue
  if op in ('set','delete','swap'):
   if n in ('manifest','bound_json','capabilities'):b[n]=canonical(edit_tree(json.loads(b[n]),e))+'\n'
   else:b[n]=edit_tree(b[n],e)
  elif op=='api_str':preserve.add(n)
  elif op=='api_bytes':b[n]=byte(b[n]);preserve.add(n)
  elif op=='api_value':b[n]=copy.deepcopy(e['value']);preserve.add(n)
  elif op=='cache_repeat':b['cache'][e['kind']]=e['text']*e['count']
  else:b[n]=edit_text(b[n],e)
 for n in ('manifest','bound_json','capabilities','delivery'):
  if n in b and n not in preserve:b[n]=byte(b[n])
 if type(b['cache'])is dict:b['cache']={k:byte(v)for k,v in b['cache'].items()}
 return b
def evaluate(c,b):
 if c['operation']=='select':return p.select(b['manifest'],b['prior'],b['schema'],b['wire'],b['bound_json'],b['capabilities'],b['cache'])
 if c['operation']=='receive':return p.receive(b['delivery'],b['capabilities'],b['cache'])
 raise AssertionError(c['operation'])
class SelectorTests(unittest.TestCase):
 def test_frozen_independent_cases(self):
  for name,h in [('SPECIFICATION.md','3d2160180cec094b597565fd6c0cfeeb6e99cc5c2fafdd071f96284a76125f40'),('author-cases.json','3effc9d5c10d705fd8ad7e74598f58d389ff7c582ab62110634baa302402a9c5'),('author-note.txt','5af45abefe56a63d16c07ac2641bd229e740ab9d1db7e041b5dc00c2e82a1976')]:self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),h)
  ok=bad=0
  for c in F['cases']:
   with self.subTest(case=c['name']):
    b=materialize(c)
    if 'error'in c:
     with self.assertRaises(p.SelectorError)as e:evaluate(c,b)
     self.assertEqual(e.exception.code,c['error']);bad+=1
    else:
     a=evaluate(c,b);x=F['expectations'][c['scenario']]
     if c['expected']['ref']=='selection_delivery':expected=(x['selection'],byte(x['delivery']))
     else:
      q=x['packages'][c['carrier']];expected=(q['acceptance'],{k:byte(v)for k,v in q['required_contexts'].items()})
     self.assertEqual(canonical(a[0]),canonical(expected[0]));self.assertEqual(a[1],expected[1]);ok+=1
     if 'recorded_comparison'in c:self.assertEqual(p.contract.compare_reports(b['manifest'],a[0]['contract_result'],{k:byte(v)for k,v in b['raw_reports'].items()}),c['recorded_comparison'])
  self.assertEqual((ok,bad),(77,132))
 def test_actual_cli_cold_and_warm(self):
  for name in ('one_cold','one_warm','three_cold'):
   c={'scenario':name,'operation':'select','edits':[]};b=materialize(c);exp=F['expectations'][name]
   with tempfile.TemporaryDirectory()as d:
    root=Path(d);args=[sys.executable,str(HERE/'carrier_selector_cli.py')];files=[]
    for k in ['capabilities','manifest','prior','schema','wire','bound_json']:
     f=root/k;f.write_bytes(byte(b[k]));label='row'if k=='wire'else k.replace('_','-');files.extend(['--'+label+'-file',str(f)])
    cache_args=[]
    for k,v in b['cache'].items():
     f=root/('cache-'+k);f.write_bytes(v);cache_args.extend(['--cache',k+'='+str(f)])
    q=subprocess.run(args+['select']+files+cache_args,capture_output=True,timeout=5);self.assertEqual(q.returncode,0,q.stderr);self.assertEqual(json.loads(q.stdout),exp['selection'])
    pkg=subprocess.run(args+['select','--emit-package']+files+cache_args,capture_output=True,timeout=5);self.assertEqual(pkg.returncode,0,pkg.stderr);self.assertEqual(pkg.stdout,byte(exp['delivery']))
    recv=subprocess.run(args+['receive','--capabilities-file',str(root/'capabilities')]+cache_args,input=pkg.stdout,capture_output=True,timeout=5);self.assertEqual(recv.returncode,0,recv.stderr);self.assertEqual(json.loads(recv.stdout),exp['packages'][exp['selection']['selected_carrier']]['acceptance'])
if __name__=='__main__':unittest.main()
