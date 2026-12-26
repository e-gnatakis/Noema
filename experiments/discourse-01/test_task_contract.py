import copy
import unittest
from task_contract import check_append
from recovery_compare import native

P="(hello NOEMA-DISCOURSE/0.1 demo a b)\n(scope s1 b registry sample-registry)\n(source e0 a https://example.org/fixture/reported)\n(claim legacy-claim a Reporter reported s1 certain (count endpoint-count 9 9 relations) (evidence e0))"
URL="https://example.org/fixture/relations"
C={"profile":"NOEMA-TASK-CONTRACT/0.2","speaker":"b","records":[
 {"type":"source","equals":{"url":URL},"refs":{}},
 {"type":"open","equals":{"scope":"s1","query":{"kind":"count","metric":"endpoint-count","unit":"relations"},"reason":"unknown_evidence"},"refs":{}},
 {"type":"depend","equals":{"scope":"s1","target":"scope-check","condition":"resolved"},"refs":{"prerequisite":"open"}}]}
GOOD=f"(source xx b {URL})\n(open yy b s1 (count endpoint-count relations) unknown_evidence)\n(depend zz b s1 scope-check resolved yy)"
BAD=GOOD.replace("scope-check","legacy-claim")

class ContractTests(unittest.TestCase):
 def test_arbitrary_generated_ids(self):
  r=check_append(P,GOOD,C);self.assertEqual(r,{"structural_valid":True,"contract_valid":True,"errors":[],"truth_verified":False,"authorization_established":False})
 def test_wrong_target_detected_neutral(self):
  sx=BAD
  js=f'["source","xx","b","{URL}"]\n["open","yy","b","s1",["count","endpoint-count","relations"],"unknown_evidence"]\n["depend","zz","b","s1","legacy-claim","resolved","yy"]'
  en=f"Source xx by b: {URL}\nOpen yy by b in s1: count endpoint-count relations; reason unknown_evidence\nDepend zz by b in s1: legacy-claim requires resolved yy"
  results=[check_append(P,native(raw,f),C)for raw,f in [(sx,"sx"),(js,"json"),(en,"english")]]
  self.assertEqual(results[0],results[1]);self.assertEqual(results[0],results[2]);r=results[0]
  self.assertTrue(r["structural_valid"]);self.assertFalse(r["contract_valid"])
  self.assertEqual(r["errors"],[{"code":"FIELD_MISMATCH","record_type":"depend","field":"target","expected":"scope-check","observed":"legacy-claim"}])
 def test_wrong_source_query_extra_or_missing(self):
  for raw in [GOOD.replace(URL,"https://example.org/wrong"),GOOD.replace("endpoint-count","other-metric"),GOOD+"\n(source extra b https://example.org/extra)","\n".join(GOOD.splitlines()[:-1])]:
   self.assertTrue(check_append(P,raw,C)["structural_valid"]);self.assertFalse(check_append(P,raw,C)["contract_valid"])
 def test_reference_to_wrong_open_even_if_structural(self):
  p=P+"\n(open priorq b s1 (count endpoint-count relations) unknown_evidence)"
  r=check_append(p,GOOD.replace("resolved yy","resolved priorq"),C)
  self.assertTrue(r["structural_valid"]);self.assertFalse(r["contract_valid"]);self.assertEqual(r["errors"][0]["code"],"REFERENCE_MISMATCH")
 def test_structural_failure_distinct(self):
  r=check_append(P,GOOD.replace("resolved yy","resolved nonexistent"),C)
  self.assertFalse(r["structural_valid"]);self.assertFalse(r["contract_valid"]);self.assertEqual(r["errors"][0]["code"],"STRUCTURAL_INVALID")
 def test_no_numeric_or_truth_oracle(self):
  c={"profile":"NOEMA-TASK-CONTRACT/0.2","speaker":"b","records":[{"type":"source","equals":{"url":URL},"refs":{}},{"type":"claim","equals":{"actor":"b","scope":"s1","mode":"observed","certainty":"certain","statement":{"kind":"count","metric":"endpoint-count","unit":"relations"}},"refs":{}}]}
  raw=f"(source e1 b {URL})\n(claim x1 b b observed s1 certain (count endpoint-count 1 4 relations) (evidence e1))"
  self.assertTrue(check_append(P,raw,c)["contract_valid"]);self.assertFalse(check_append(P,raw,c)["truth_verified"])
  c["records"][1]["equals"]["statement"]["passed"]=29
  with self.assertRaises(ValueError):check_append(P,raw,c)
 def test_invalid_contract_duplicate_or_unknown_ref(self):
  for c in [dict(C,records=C["records"]+C["records"][:1]),dict(C,records=[dict(C["records"][2],refs={"prerequisite":"claim"})]),dict(C,unknown=True)]:
   with self.assertRaises(ValueError):check_append(P,GOOD,c)
 def test_impossible_contract_enum_and_reference_kind(self):
  c=copy.deepcopy(C);c["records"][2]["equals"]["condition"]="maybe"
  with self.assertRaises(ValueError):check_append(P,GOOD,c)
  c=copy.deepcopy(C);c["records"][2]["refs"]["prerequisite"]="source"
  with self.assertRaises(ValueError):check_append(P,GOOD,c)
 def test_expected_evidence_role_exact(self):
  c={"profile":C["profile"],"speaker":"b","records":[{"type":"source","equals":{"url":URL},"refs":{}},{"type":"claim","equals":{"actor":"b","scope":"s1","mode":"observed"},"refs":{"evidence":"source"}}]}
  good=f"(source e1 b {URL})\n(claim x1 b b observed s1 certain (count endpoint-count 1 4 relations) (evidence e1))"
  self.assertTrue(check_append(P,good,c)["contract_valid"])
  bad=good.replace("(evidence e1)","(evidence e0)")
  r=check_append(P,bad,c);self.assertTrue(r["structural_valid"]);self.assertFalse(r["contract_valid"]);self.assertEqual(r["errors"][0]["code"],"REFERENCE_MISMATCH")
 def test_no_authorization_and_unknown_kind_rejected(self):
  r=check_append(P,GOOD+"\n(authorize z1 b s1)",C);self.assertFalse(r["structural_valid"]);self.assertFalse(r["authorization_established"])
  r=check_append(P,GOOD+"\n(source z1 b https://example.org/extra)",C);self.assertTrue(r["structural_valid"]);self.assertFalse(r["contract_valid"]);self.assertFalse(r["authorization_established"])
 def test_explicit_incompatible_claim_dependency_rejected(self):
  c={"profile":C["profile"],"speaker":"b","records":[{"type":"claim","equals":{"statement":{"kind":"fact","predicate":"sealed","subject":"gateway"}},"refs":{}},{"type":"depend","equals":{"condition":"all-pass"},"refs":{"prerequisite":"claim"}}]}
  with self.assertRaises(ValueError):check_append(P,GOOD,c)
 def test_cli_malformed_duplicate_keys_no_false_success(self):
  import subprocess,sys,json
  from pathlib import Path
  cli=Path(__file__).parent/"task_contract.py"
  text='{"prior":'+json.dumps(P)+',"append":'+json.dumps(GOOD)+',"contract":'+json.dumps(C)+',"contract":'+json.dumps(C)+'}'
  r=subprocess.run([sys.executable,str(cli)],input=text.encode(),capture_output=True,check=False)
  self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"")
 def test_cli_malformed_url_surrogate_and_limit(self):
  import subprocess,sys,json
  from pathlib import Path
  cli=Path(__file__).parent/"task_contract.py"
  for url in [URL+"\ud800",URL+"x"*1025]:
   c=copy.deepcopy(C);c["records"][0]["equals"]["url"]=url
   text=json.dumps({"prior":P,"append":GOOD,"contract":c})
   r=subprocess.run([sys.executable,str(cli)],input=text.encode(),capture_output=True,check=False)
   self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertEqual(r.stderr,b"Invalid task contract or input\n")
