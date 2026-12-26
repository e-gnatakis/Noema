"""Independent frozen task-role controls; existing discourse contract unchanged."""
import hashlib,json,subprocess,sys,unittest
from pathlib import Path
HERE=Path(__file__).parent
import task_role_contract as p
F=json.loads((HERE/'author-cases.json').read_bytes())
class RoleContractTests(unittest.TestCase):
 def test_frozen_independent_expectations(self):
  for name,h in [('SPECIFICATION.md','4791cb8f2b1877f7d7e2a8e8b9d93470cabc1dc855a907d61ae58774ff64588b'),('author-cases.json','2e18a8cd8e6572905f2d113d263f397d3e5b88293e71bcac72903ff030d9b986'),('author-note.txt','c1f3f243d3406d1a3a12513666c50d58f2cd7e78bb017a0a0468b3420af29e78')]:
   self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),h)
  tally={'accepted':0,'contract_refused':0,'structural_refused':0,'stale':0,'malformed':0}
  for c in F['cases']:
   with self.subTest(case=c['name']):
    exp=c['expected'];a=c['input']
    if exp=={'exception':'ValueError'}:
     with self.assertRaises(ValueError):p.check_append(**a)
     tally['malformed']+=1
    else:
     got=p.check_append(**a);self.assertEqual(got,exp)
     if got['contract_valid']:tally['accepted']+=1
     elif got['prior_binding_match']is False:tally['stale']+=1
     elif not got['structural_valid']:tally['structural_refused']+=1
     else:tally['contract_refused']+=1
  self.assertEqual(tally,{'accepted':6,'contract_refused':24,'structural_refused':8,'stale':2,'malformed':10})
 def test_cli_exact_success_refusal_malformed(self):
  cases={c['name']:c for c in F['cases']};script=HERE/'task_role_contract.py'
  for name in ('baseline','crossed_evidence_both_claims','stale_prior_exact_pin','duplicate_evidence_id_structural','contract_duplicate_logical_role'):
   c=cases[name];exp=c['expected'];q=subprocess.run([sys.executable,str(script)],input=json.dumps(c['input']).encode(),capture_output=True,timeout=5)
   if 'exception'in exp:self.assertEqual((q.returncode,q.stdout),(2,b''));self.assertTrue(q.stderr)
   else:self.assertEqual(q.returncode,0 if exp['contract_valid']else 2);self.assertEqual(json.loads(q.stdout),exp);self.assertEqual(q.stderr,b'')
  for raw in (b'{"prior":"x","prior":"y","append":"z","contract":{}}',b'{"prior":null,"append":null,"contract":{},"extra":true}',b'not-json'):
   q=subprocess.run([sys.executable,str(script)],input=raw,capture_output=True,timeout=5);self.assertEqual((q.returncode,q.stdout),(2,b''));self.assertTrue(q.stderr)
if __name__=='__main__':unittest.main()
