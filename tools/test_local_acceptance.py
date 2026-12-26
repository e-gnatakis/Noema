import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import local_acceptance as p

class LocalAcceptance(unittest.TestCase):
 def test_actual_complete_gate(self):
  out=p.run();self.assertEqual(out['status'],'PASS',out);self.assertEqual([x['status']for x in out['checks']],['PASS']*6)
  self.assertFalse(out['production_ready']);self.assertIn('cross-provider blind interoperability',out['not_established'])
  stage={x['name']:x['detail']for x in out['checks']}
  self.assertEqual(stage['fixture-integrity']['verified_fixture_files'],11)
  self.assertEqual(stage['python-node-native']['node_exact_decode_states'],5)
  self.assertEqual(stage['public-cnf-report-pipeline']['recorded_report_comparison'],'MATCH')
  self.assertEqual(stage['guard-policy-pipeline']['guarded_dependency'],'blocked_live_conflict')
  self.assertTrue(stage['public-cnf-report-pipeline']['reverse_carrier_valid_contract_rejected'])
 def test_missing_node_not_a_pass(self):
  out=p.run(node=False);self.assertEqual(out['status'],'INCOMPLETE');self.assertEqual([x['status']for x in out['checks']],['PASS','NOT_AVAILABLE']+['NOT_RUN']*4);self.assertFalse(out['production_ready'])
 def test_tampered_fixture_fails_before_runtime(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);(root/'tools').mkdir();shutil.copyfile(p.ROOT/'tools/local-acceptance-plan.json',root/'tools/local-acceptance-plan.json')
   plan=json.loads((root/'tools/local-acceptance-plan.json').read_text());first=root/plan['files'][0]['path'];first.parent.mkdir(parents=True);first.write_bytes(b'changed source')
   out=p.run(root,node=False);self.assertEqual(out['status'],'FAIL');self.assertEqual([x['status']for x in out['checks']],['FAIL']+['NOT_RUN']*5)
 def test_real_cli_machine_and_human(self):
  cmd=[sys.executable,str(p.ROOT/'tools/local_acceptance.py')]
  a=subprocess.run(cmd+['--json'],capture_output=True,timeout=40);self.assertEqual(a.returncode,0,a.stderr);self.assertEqual(json.loads(a.stdout)['status'],'PASS')
  b=subprocess.run(cmd,capture_output=True,timeout=40);self.assertEqual(b.returncode,0,b.stderr);self.assertIn(b'NOEMA local experimental acceptance: PASS',b.stdout);self.assertIn(b'NOT ESTABLISHED:',b.stdout)
 def test_wrong_compact_replay_fields_cannot_pass_gate(self):
  from unittest.mock import patch
  original=p.codecs
  for field in ('canonical_wire_sha256','policy_satisfied'):
   with self.subTest(field=field):
    def altered(root):
     modules=list(original(root));projection=modules[-1];replay=projection.replay
     def bad(raw,wire):
      out=replay(raw,wire)
      if field=='canonical_wire_sha256':out[field]='0'*64
      else:out[field]={'d1':True}
      return out
     projection.replay=bad
     return tuple(modules)
    with patch.object(p,'codecs',side_effect=altered):out=p.run()
    self.assertEqual(out['status'],'FAIL',out)
    self.assertEqual(out['checks'][-1]['name'],'guard-policy-pipeline')
    self.assertEqual(out['checks'][-1]['status'],'FAIL')
if __name__=='__main__':unittest.main()
