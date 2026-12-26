import base64,copy,hashlib,json,subprocess,sys,unittest
from pathlib import Path
from task_receipt import build_receipt,replay_receipt,canonical_json
from evidence_count import verify_count
URL="https://example.org/pinned/revision/registry.json"
DATA=b'{"entries":[{"id":"a","status":"candidate"},{"id":"b","status":"reviewed"}]}'
M={"profile":"NOEMA-LOCAL-COUNT/0.1","claim_id":"c1","source_url":URL,"sha256":hashlib.sha256(DATA).hexdigest(),"scope":{"dimension":"registry","target":"sample"},"metric":"candidate-records","unit":"registry-records","collection":"entries","id_field":"id","filter_field":"status","filter_value":"candidate"}
P=f"(hello NOEMA-DISCOURSE/0.1 demo a b)\n(scope s1 b registry sample)\n(source e1 b {URL})"
A="(claim c1 b b observed s1 certain (count candidate-records 1 2 registry-records) (evidence e1))\n(depend d1 b s1 coverage all-pass c1)"
C={"profile":"NOEMA-TASK-CONTRACT/0.2","speaker":"b","records":[{"type":"claim","equals":{"actor":"b","scope":"s1","mode":"observed","certainty":"certain","statement":{"kind":"count","metric":"candidate-records","unit":"registry-records"}},"refs":{}},{"type":"depend","equals":{"scope":"s1","target":"coverage","condition":"all-pass"},"refs":{"prerequisite":"claim"}}]}
class ReceiptTests(unittest.TestCase):
 def make(self,p=P,a=A,c=C,m=M,data=DATA):return build_receipt(p,a,c,m,data)
 def test_bounded_match_and_all_hashes(self):
  r=self.make();self.assertEqual(r["status"],"MATCH");self.assertTrue(r["claim_binding_valid"] and r["task_contract"]["contract_valid"]);self.assertEqual(r["evidence"]["status"],"MATCH")
  self.assertFalse(r["scientific_truth_verified"] or r["authorization_established"]);self.assertEqual(r["issues"],[])
  h=r["input_hashes"];self.assertEqual(h,{"prior_utf8_sha256":hashlib.sha256(P.encode()).hexdigest(),"append_utf8_sha256":hashlib.sha256(A.encode()).hexdigest(),"task_contract_canonical_json_sha256":hashlib.sha256(canonical_json(C)).hexdigest(),"evidence_manifest_canonical_json_sha256":hashlib.sha256(canonical_json(M)).hexdigest(),"evidence_bytes_sha256":hashlib.sha256(DATA).hexdigest()})
  body=dict(r);d=body.pop("receipt_body_canonical_json_sha256");self.assertEqual(d,hashlib.sha256(canonical_json(body)).hexdigest())
 def test_prior_valid_claim_attack(self):
  p=P+"\n"+A.split("\n")[0].replace("c1","old")
  manifest=dict(M,claim_id="old")
  append=A.replace("1 2","2 2")
  self.assertEqual(verify_count(p+"\n"+append,manifest,DATA)["status"],"MATCH")
  r=self.make(p=p,a=append,m=manifest)
  self.assertTrue(r["task_contract"]["contract_valid"]);self.assertFalse(r["claim_binding_valid"]);self.assertEqual(r["status"],"INCONCLUSIVE");self.assertIsNone(r["evidence"])
  self.assertIn("MANIFEST_NOT_UNIQUE_NEW_CLAIM",r["issues"])
 def test_false_count_contract_pass(self):
  r=self.make(a=A.replace("1 2","2 2"));self.assertEqual(r["status"],"MISMATCH");self.assertTrue(r["task_contract"]["contract_valid"]);self.assertEqual(r["evidence"]["status"],"MISMATCH")
 def test_both_fail_visible(self):
  r=self.make(a=A.replace("coverage","wrong").replace("1 2","2 2"));self.assertFalse(r["task_contract"]["contract_valid"]);self.assertEqual(r["evidence"]["status"],"MISMATCH");self.assertEqual(r["issues"],["TASK_CONTRACT_MISMATCH","PINNED_COUNT_MISMATCH"])
 def test_contract_mismatch_count_matches(self):
  r=self.make(a=A.replace("coverage","wrong"));self.assertFalse(r["task_contract"]["contract_valid"]);self.assertEqual(r["evidence"]["status"],"MATCH");self.assertEqual(r["status"],"MISMATCH")
 def test_pin_mismatch_inconclusive_visible(self):
  r=self.make(data=DATA+b" ");self.assertEqual(r["status"],"INCONCLUSIVE");self.assertTrue(r["task_contract"]["contract_valid"]);self.assertEqual(r["evidence"]["reason"],"DIGEST_MISMATCH")
  r=self.make(p=P.replace(URL,"https://example.org/stale"));self.assertEqual(r["status"],"INCONCLUSIVE");self.assertEqual(r["evidence"]["reason"],"SOURCE_BINDING_MISMATCH")
 def test_invalid_transcript(self):
  r=self.make(a=A.replace("(evidence e1)","(evidence missing)"));self.assertEqual(r["status"],"INCONCLUSIVE");self.assertFalse(r["task_contract"]["structural_valid"]);self.assertIsNone(r["evidence"])
 def test_uncertain_and_withdrawn_appended_claim(self):
  c=copy.deepcopy(C);c["records"][0]["equals"].pop("certainty")
  r=self.make(a=A.replace("certain","uncertain"),c=c);self.assertTrue(r["task_contract"]["contract_valid"]);self.assertEqual(r["evidence"]["reason"],"CLAIM_NOT_APPLICABLE");self.assertEqual(r["status"],"INCONCLUSIVE")
  c=copy.deepcopy(C);c["records"].append({"type":"withdraw","equals":{"actor":"b"},"refs":{"old":"claim"}})
  r=self.make(a=A+"\n(withdraw w1 b b c1 (evidence e1))",c=c);self.assertTrue(r["task_contract"]["contract_valid"]);self.assertEqual(r["evidence"]["reason"],"CLAIM_NOT_APPLICABLE");self.assertEqual(r["status"],"INCONCLUSIVE")
 def test_multiple_claims_not_bound(self):
  r=self.make(a=A+"\n(claim c2 b b observed s1 certain (count candidate-records 1 2 registry-records) (evidence e1))")
  self.assertFalse(r["claim_binding_valid"]);self.assertIsNone(r["evidence"]);self.assertEqual(r["status"],"MISMATCH")
 def test_replay_deterministic_canonical_key_order(self):
  r=self.make();contract=dict(reversed(list(C.items())));manifest=dict(reversed(list(M.items())))
  self.assertTrue(replay_receipt(r,P,A,contract,manifest,DATA)["replay_consistent"])
  self.assertFalse(replay_receipt(r,P,A,C,M,DATA+b" ")["replay_consistent"])
  self.assertFalse(replay_receipt(r,P,A.replace("coverage","wrong"),C,M,DATA)["replay_consistent"])
  self.assertFalse(replay_receipt(r,P,A,C,dict(M,filter_value="reviewed"),DATA)["replay_consistent"])
 def test_forged_receipt_self_hash_not_enough(self):
  r=self.make();f=copy.deepcopy(r);f["authorization_established"]=True
  f.pop("receipt_body_canonical_json_sha256");f["receipt_body_canonical_json_sha256"]=hashlib.sha256(canonical_json(f)).hexdigest()
  self.assertFalse(replay_receipt(f,P,A,C,M,DATA)["replay_consistent"])
  f=copy.deepcopy(r);f["claim_binding_valid"]=1
  self.assertFalse(replay_receipt(f,P,A,C,M,DATA)["replay_consistent"])
 def test_cli_build_and_replay_status(self):
  cli=Path(__file__).parent/"task_receipt.py"
  def call(cmd,d):return subprocess.run([sys.executable,str(cli),cmd],input=json.dumps(d).encode(),capture_output=True,check=False)
  d={"prior":P,"append":A,"contract":C,"manifest":M,"evidence_base64":base64.b64encode(DATA).decode()}
  r=call("build",d);self.assertEqual(r.returncode,0);got=json.loads(r.stdout);self.assertEqual(got,self.make())
  wrong=dict(d,append=A.replace("1 2","2 2"));r=call("build",wrong);self.assertEqual(r.returncode,1);receipt=json.loads(r.stdout)
  # Replaying a known mismatch says consistent, not accepted.
  r=call("replay",dict(wrong,expected_receipt=receipt));self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)["receipt"]["status"],"MISMATCH")
  r=call("replay",dict(d,expected_receipt=receipt));self.assertEqual(r.returncode,1);self.assertFalse(json.loads(r.stdout)["replay_consistent"])
  r=call("build",dict(d,evidence_base64="!"));self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertEqual(r.stderr,b"Invalid task receipt input\n")
if __name__=="__main__":unittest.main()
