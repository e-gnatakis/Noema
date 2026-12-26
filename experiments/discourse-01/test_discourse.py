import unittest
from discourse import inspect_transcript,decode_transcript
BASE="""(hello NOEMA-DISCOURSE/0.1 test a b)
(scope s1 b group G)
(source e1 b https://example.org/study/one)
(claim c1 b A alleged s1 certain (count matches 5 5 observations) (evidence e1))
(claim c2 b B observed s1 certain (count matches 4 5 observations) (evidence e1))"""
def tx(*x):return "\n".join(x)
class TestDiscourse(unittest.TestCase):
 def test_conflict_and_withdraw(self):
  r=inspect_transcript(tx(BASE,"(conflict f1 b c1 c2)","(withdraw w1 b A c1 (evidence e1))"))
  self.assertEqual(r["claim_states"]["c1"],"withdrawn");self.assertEqual(r["conflict_states"]["f1"],"historical");self.assertFalse(r["authorization_established"])
 def test_correction(self):
  r=inspect_transcript(tx(BASE,"(claim c3 b B observed s1 certain (count matches 5 5 observations) (evidence e1))","(correct x1 b B c2 c3 (evidence e1))","(depend d1 b s1 gate all-pass c2)"))
  self.assertEqual(r["successors"],{"c2":"c3"});self.assertEqual(r["dependency_states"]["d1"],"unknown")
 def test_open_answer_stale(self):
  b=tx(BASE,"(open o1 b s1 (count matches observations) unknown_evidence)","(answer a1 b o1 c2)","(depend d1 b s1 gate resolved o1)")
  self.assertEqual(inspect_transcript(b)["dependency_states"]["d1"],"met")
  self.assertEqual(inspect_transcript(tx(b,"(withdraw w1 b B c2 (evidence e1))"))["open_states"]["o1"],"stale")
 def test_negative(self):
  for x in ["(dispute f1 b c1 c2)","(withdraw w1 b A c2 (evidence e1))","(claim c3 b B observed s1 certain (count matches 6 5 observations) (evidence e1))","(claim c3 b B observed s1 certain (fact analyzed raw unknown) (evidence e1))","(scope s2 x group H)","(conflict f1 b c1 c1)","(source e2 b http://example.org/a)","(claim c3 b B observed s1 certain (count matches 4 5 observations) (evidence nope))"]:
   with self.subTest(x=x),self.assertRaises(ValueError):inspect_transcript(tx(BASE,x))
 def test_encode_exact(self):
  from discourse import encode_transcript
  self.assertEqual(encode_transcript(decode_transcript(BASE)),BASE)
 def test_reported_resolution_can_coexist_with_conflict(self):
  raw=tx(BASE,"(conflict f1 b c1 c2)","(open o1 b s1 (count matches observations) unknown_evidence)","(answer a1 b o1 c2)","(depend d1 b s1 gate resolved o1)")
  r=inspect_transcript(raw);self.assertEqual(r["conflict_states"]["f1"],"live");self.assertEqual(r["open_states"]["o1"],"resolved");self.assertEqual(r["dependency_states"]["d1"],"met");self.assertFalse(r["authorization_established"])
 def test_cli_render_preserves_evidence_and_current_states(self):
  import subprocess,sys
  from pathlib import Path
  raw=tx(BASE,"(conflict f1 b c1 c2)","(open o1 b s1 (count matches observations) unknown_evidence)","(answer a1 b o1 c2)","(depend d1 b s1 gate resolved o1)","(withdraw w1 b B c2 (evidence e1))")
  r=subprocess.run([sys.executable,str(Path(__file__).parent/"discourse_cli.py"),"render"],input=raw.encode(),capture_output=True,check=True)
  s=r.stdout.decode()
  for expected in ("evidence=e1","b records reported values differ","state=historical","reported answer state=stale","recorded prerequisite=unknown","No authority established"):self.assertIn(expected,s)
