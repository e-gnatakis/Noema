import copy,hashlib,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import patch
import compare_carriers as q
HERE=Path(__file__).parent
REPORT_SHA="8fb08b599fa09b7a628d32f68e168d30dfc7ca07f41a1803707e93a0095f27ce"
class CrossCarrierTests(unittest.TestCase):
 def test_plan_and_actual_report_regeneration(self):
  plan=q.load_plan();self.assertEqual(len(plan["cases"]),8)
  self.assertEqual(hashlib.sha256((HERE/"comparison-plan.json").read_bytes()).hexdigest(),q.PLAN_SHA)
  r=q.run();raw=(HERE/"actual-comparison-report.json").read_bytes()
  self.assertEqual(hashlib.sha256(raw).hexdigest(),REPORT_SHA);self.assertEqual(r,json.loads(raw));self.assertTrue(r["all_preregistered_expectations_met"])
  self.assertEqual(sum(len(c["arms"])for c in r["cases"]),24)
 def test_equal_wrong_projections_not_source_fidelity(self):
  r={c["name"]:c for c in q.run()["cases"]}
  expected={"all_omit_recording_scope":"positive_completeness","all_wrong_recording_scope_role":"roles","all_wrong_object_origin":"source_origins"}
  self.assertTrue(r["all_originals"]["all_canonical_accepted"])
  for name,stage in expected.items():
   c=r[name];self.assertEqual(c["all_projection_equal"],"EQUAL");self.assertFalse(c["all_canonical_accepted"])
   for a in c["arms"].values():
    self.assertEqual(a["local_projection"],"RESOLVED");self.assertFalse(a["canonical_accepted"]);self.assertIn(stage,a["canonical_failed_stages"])
  for a in r["all_omit_recording_scope"]["arms"].values():self.assertIsNone(a["recorded_scope_limit"])
  for a in r["all_wrong_recording_scope_role"]["arms"].values():self.assertEqual(a["recorded_scope_limit"]["arguments"]["proposition"],"P1")
  for a in r["all_wrong_object_origin"]["arms"].values():self.assertEqual(a["p2_object_origins"],[{"kind":"turn","turn_id":"t4"}])
 def test_mixed_and_broken_not_equated(self):
  r={c["name"]:c for c in q.run()["cases"]};self.assertEqual(r["mixed_wrong_role"]["pairwise_exact_projection"],{"graph__drt":"DIFFERENT","graph__ast":"EQUAL","drt__ast":"DIFFERENT"})
  self.assertEqual(set(r["mixed_all_distinct"]["pairwise_exact_projection"].values()),{"DIFFERENT"})
  self.assertEqual(set(r["all_carriers_broken"]["pairwise_exact_projection"].values()),{"NOT_EVALUATED"})
  self.assertEqual(r["mixed_broken"]["pairwise_exact_projection"],{"graph__drt":"NOT_EVALUATED","graph__ast":"EQUAL","drt__ast":"NOT_EVALUATED"})
  for a in r["all_carriers_broken"]["arms"].values():self.assertIsNone(a["canonical_accepted"]);self.assertIsNone(a["projection_sha256"])
 def test_actual_direct_projection_equal_even_without_gold(self):
  p=q.load_plan();actual=[]
  with patch.object(q.cp,"load_gold",side_effect=RuntimeError("gold not accessible")):
   for n,(project,_,_)in q.ARMS.items():
    raw,_=q.load_inputs(n,p["carrier_pins"][n]);d,t=project(raw);actual.append(q.encode(d))
    self.assertEqual(len(t["records"]),75)
  self.assertEqual(len(set(actual)),1);self.assertEqual(q.digest(actual[0]),p["expected_projection_hashes"]["original"])
 def test_tampered_pins_fail_closed(self):
  p=q.load_plan();bad=copy.deepcopy(p["carrier_pins"]["graph"]);bad["author_sha256"]="0"*64
  with self.assertRaises(ValueError):q.load_inputs("graph",bad)
  loaded=q.load_inputs("graph",p["carrier_pins"]["graph"]);arm=copy.deepcopy(p["cases"][1]["arms"]["graph"]);arm["input_sha256"]="0"*64
  with self.assertRaises(ValueError):q.actual_input("graph",arm,loaded)
 def test_cli_summary_and_exact_bytes(self):
  cli=HERE/"compare_carriers.py"
  r=subprocess.run([sys.executable,str(cli)],capture_output=True,check=True);self.assertEqual(r.stdout,(HERE/"actual-comparison-report.json").read_bytes())
  r=subprocess.run([sys.executable,str(cli),"--summary"],capture_output=True,check=True)
  self.assertIn(b"Equality is not source fidelity.",r.stdout);self.assertIn(b"NOT_EVALUATED",r.stdout);self.assertIn(b"not token or quality scores",r.stdout)
if __name__=="__main__":unittest.main()
