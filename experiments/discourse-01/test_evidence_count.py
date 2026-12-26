import base64,copy,hashlib,json,subprocess,sys,unittest
from pathlib import Path
from evidence_count import verify_count,MAX_EVIDENCE
from task_contract import check_append
URL="https://example.org/pinned/revision/registry.json"
DATA=b'{"schema":"fictional","entries":[{"id":"a","status":"candidate"},{"id":"b","status":"reviewed"},{"id":"c","status":"candidate"}]}'
M={"profile":"NOEMA-LOCAL-COUNT/0.1","claim_id":"c1","source_url":URL,"sha256":hashlib.sha256(DATA).hexdigest(),"scope":{"dimension":"registry","target":"sample"},"metric":"candidate-records","unit":"registry-records","collection":"entries","id_field":"id","filter_field":"status","filter_value":"candidate"}
P=f"(hello NOEMA-DISCOURSE/0.1 demo a b)\n(scope s1 b registry sample)\n(source e1 b {URL})"
GOOD=P+"\n(claim c1 b b observed s1 certain (count candidate-records 2 3 registry-records) (evidence e1))"
BAD=GOOD.replace("2 3","3 3")
def with_pin(data):
 return dict(M,sha256=hashlib.sha256(data).hexdigest())
class EvidenceCountTests(unittest.TestCase):
 def check(self,raw=GOOD,m=M,data=DATA):return verify_count(raw,m,data)
 def test_match(self):
  r=self.check();self.assertEqual((r["status"],r["computed"],r["reported"]),("MATCH",{"passed":2,"total":3},{"passed":2,"total":3}))
  self.assertTrue(r["source_binding_valid"] and r["digest_match"] and r["count_match"]);self.assertFalse(r["scientific_truth_verified"] or r["authorization_established"])
  self.assertEqual(r["binding"]["scope"],M["scope"])
 def test_false_count_passes_contract_but_fails_evidence(self):
  contract={"profile":"NOEMA-TASK-CONTRACT/0.2","speaker":"b","records":[{"type":"claim","equals":{"actor":"b","scope":"s1","mode":"observed","certainty":"certain","statement":{"kind":"count","metric":"candidate-records","unit":"registry-records"}},"refs":{}}]}
  self.assertTrue(check_append(P,BAD.split("\n")[-1],contract)["contract_valid"])
  r=self.check(BAD);self.assertEqual(r["status"],"MISMATCH");self.assertFalse(r["count_match"]);self.assertTrue(r["digest_match"])
 def test_tampered_file_and_wrong_pin(self):
  for data in (DATA+b" ",DATA.replace(b'"reviewed"',b'"candidate"')):
   r=self.check(data=data);self.assertEqual(r["reason"],"DIGEST_MISMATCH");self.assertIsNone(r["computed"])
  r=self.check(m=dict(M,sha256="0"*64));self.assertEqual(r["reason"],"DIGEST_MISMATCH")
 def test_wrong_source_and_extra_evidence(self):
  r=self.check(GOOD.replace(URL,"https://example.org/other"));self.assertEqual(r["reason"],"SOURCE_BINDING_MISMATCH")
  raw=GOOD.replace("(claim c1","(source e2 b https://example.org/other)\n(claim c1").replace("(evidence e1)","(evidence e1 e2)")
  self.assertEqual(self.check(raw)["reason"],"SOURCE_BINDING_MISMATCH")
 def test_wrong_scope_metric_unit_and_uncertain(self):
  for raw in [GOOD.replace("registry sample","registry other"),GOOD.replace("candidate-records","wrong"),GOOD.replace("registry-records","wrong"),GOOD.replace("certain","uncertain"),GOOD.replace("observed","reported")]:
   self.assertEqual(self.check(raw)["reason"],"CLAIM_NOT_APPLICABLE")
 def test_inactive_claim_not_verified(self):
  self.assertEqual(self.check(GOOD+"\n(withdraw w1 b b c1 (evidence e1))")["reason"],"CLAIM_NOT_APPLICABLE")
  raw=GOOD+"\n(claim c2 b b observed s1 certain (count candidate-records 1 3 registry-records) (evidence e1))\n(correct r1 b b c1 c2 (evidence e1))"
  self.assertEqual(self.check(raw)["reason"],"CLAIM_NOT_APPLICABLE")
 def test_invalid_claim_transcript(self):
  self.assertEqual(self.check(m=dict(M,claim_id="bogus"))["reason"],"CLAIM_NOT_FOUND")
  self.assertEqual(self.check(GOOD.replace("(evidence e1)","(evidence missing)"))["reason"],"INVALID_TRANSCRIPT")
 def test_malformed_pinned_json(self):
  for data in (b'{"entries":[],"entries":[]}',b'{"entries":[{"id":"x","status":"candidate"},{"id":"x","status":"reviewed"}]}',b'{"entries":[{"id":"x"}]}',b'{"entries":[{"id":"x","status":true}]}',b'{"entries":{}}',b'{"entries":[{"id":"x","status":"candidate","unused":"\\ud800"}]}',b'{"entries":[],"v":NaN}',b'{"entries":[],"v":1e999}',b'{"entries":[null]}'):
   r=self.check(m=with_pin(data),data=data);self.assertTrue(r["digest_match"]);self.assertEqual(r["reason"],"INVALID_EVIDENCE");self.assertFalse(r["count_match"])
 def test_literal_not_substring_and_zero_total(self):
  data=b'{"entries":[{"id":"a","status":"Candidate"},{"id":"b","status":"candidate-extra"}]}'
  r=self.check(GOOD.replace("2 3","0 2"),with_pin(data),data);self.assertTrue(r["count_match"])
  data=b'{"entries":[]}'
  r=self.check(GOOD.replace("2 3","0 0"),with_pin(data),data);self.assertTrue(r["count_match"])
  # 0/0 metadata count is a count match, not authorization or dependency fulfillment.
  self.assertFalse(r["authorization_established"])
 def test_malformed_manifest_and_bound(self):
  for m in (dict(M,sha256="x"),dict(M,source_url=URL+"\ud800"),dict(M,extra=True),dict(M,scope={"dimension":"registry"}),dict(M,filter_field="")):
   with self.assertRaises((ValueError,UnicodeError)):self.check(m=m)
  with self.assertRaises(ValueError):self.check(data=b"x"*(MAX_EVIDENCE+1))
 def test_cli_status_and_malformed(self):
  cli=Path(__file__).parent/"evidence_count.py"
  def call(txt):return subprocess.run([sys.executable,str(cli)],input=txt,capture_output=True,check=False)
  d={"transcript":GOOD,"manifest":M,"evidence_base64":base64.b64encode(DATA).decode()}
  self.assertEqual(call(json.dumps(d).encode()).returncode,0)
  r=call(json.dumps(dict(d,transcript=BAD)).encode());self.assertEqual(r.returncode,1);self.assertEqual(json.loads(r.stdout)["status"],"MISMATCH")
  r=call(json.dumps(dict(d,manifest=dict(M,sha256="0"*64))).encode());self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)["status"],"INCONCLUSIVE")
  for text in (json.dumps(dict(d,evidence_base64="!")).encode(),json.dumps(dict(d,manifest=dict(M,source_url=URL+"\ud800"))).encode(),b'{"transcript":"x","transcript":"y"}'):
   r=call(text);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertEqual(r.stderr,b"Invalid count evidence input or manifest\n")
if __name__=="__main__":unittest.main()
