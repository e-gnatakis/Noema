import hashlib,json,random,subprocess,sys,unittest
from pathlib import Path
import guard as g
import freeze_guard_vectors as b
HERE=Path(__file__).parent;F=json.loads((HERE/"guard-vectors.json").read_text())
class GuardTests(unittest.TestCase):
 def test_original_frozen_expected_raw_and_guarded_decisions(self):
  self.assertEqual(hashlib.sha256((HERE/"guard-vectors.json").read_bytes()).hexdigest(),"15bcd83fc570bcf3294e12bbc17cb8a418ba8f9cd60c3970e679ad29b0920458")
  self.assertEqual(hashlib.sha256((HERE/"SPECIFICATION.md").read_bytes()).hexdigest(),F["spec_sha256"])
  self.assertEqual(hashlib.sha256((HERE/"grammar-author-cases.json").read_bytes()).hexdigest(),F["author_sha256"])
  n=bad=0
  for c in F["cases"]:
   with self.subTest(case=c["name"]):
    if not c["valid"]:
     with self.assertRaises(ValueError):g.evaluate(c["transcript"])
     bad+=1;continue
    report=g.evaluate(c["transcript"]);exp=c["expect"];self.assertEqual({k:report[k]for k in exp},exp)
    self.assertEqual(report["canonical_wire_sha256"],hashlib.sha256(c["transcript"].encode()).hexdigest())
    d,s=g.decode(c["transcript"]);p=g.SUPPORTED[d["profile"]]
    self.assertEqual(report["raw_dependency_states"],p.inspect_transcript(c["transcript"])["dependency_states"])
    self.assertEqual(set(report["decisions"]),set(s["dependency_states"]));self.assertFalse(report["authorization_established"]);n+=1
  self.assertEqual((n,bad),(28,20))
 def test_raw_state_remains_met_without_authority_on_conflict(self):
  w=b.w(b.C,b.D,b.F,b.DEP);before=g.p4.inspect_transcript(w);r=g.evaluate(w);after=g.p4.inspect_transcript(w)
  self.assertEqual(before,after);self.assertEqual(before["dependency_states"],{"d1":"met"});self.assertEqual(before["conflict_states"],{"f1":"live"})
  self.assertEqual(r["decisions"]["d1"],b.dec("met","c1",["f1"]));self.assertFalse(r["authorization_established"])
 def test_stale_resolved_answer_exact_support_and_no_successor_inference(self):
  c3=b.C.replace("claim c1","claim c3").replace("affirm","deny")
  w=b.w(b.C,b.D,b.F,b.Q,b.A,c3,"(correct r1 a Author c1 c3 (evidence e1))",b.RQ,b.DEP)
  x=g.evaluate(w);self.assertEqual(x["decisions"]["d1"],b.dec("unknown","c1"));self.assertEqual(x["decisions"]["d2"],b.dec("unknown","c1"))
  y=g.evaluate(w+"\n(answer a2 b q1 c3)")
  self.assertEqual(y["decisions"]["d2"],b.dec("met","c3"));self.assertEqual(y["decisions"]["d1"],b.dec("unknown","c1"));self.assertFalse(y["authorization_established"])
 def test_guard_does_not_infer_conflicts_or_stance_or_policy_authority(self):
  w=b.w(b.C,b.D,b.DEP,"(stance t1 a Author reported s1 certain c1 withhold (evidence e1))")
  r=g.evaluate(w);self.assertEqual(r["decisions"]["d1"],b.dec("met","c1"));self.assertFalse(r["authorization_established"])
 def test_deterministic_history_insertion_60(self):
  rng=random.Random(44)
  for _ in range(60):
   certainty=rng.choice(("certain","uncertain"));c=b.C.replace("certain",certainty)
   polarity=rng.choice(("affirm","deny"));c=c.replace("affirm",polarity)
   other=b.D.replace("deny","affirm"if polarity=="deny"else"deny")
   withdraw=rng.choice((True,False));parts=[c,other,b.F,b.DEP]
   if withdraw:parts.append("(withdraw w1 b Reviewer c2 (evidence e1))")
   w=b.w(*parts);r=g.evaluate(w);raw="unknown"if certainty=="uncertain"else"met"if polarity=="affirm"else"unmet"
   self.assertEqual(r["decisions"]["d1"],b.dec(raw,"c1",[]if withdraw else["f1"]))
   self.assertEqual(g.p4.inspect_transcript(w)["dependency_states"],r["raw_dependency_states"])
 def test_cli_malformed_and_exact_canonical_hash(self):
  cli=HERE/"guard_cli.py";w=b.w(b.C,b.D,b.F,b.DEP)
  def run(raw):return subprocess.run([sys.executable,str(cli),"check"],input=raw,capture_output=True,check=False)
  r=run((w+"\n").encode());self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout),g.evaluate(w))
  for raw in(b"\xff",b"x"*(g.MAX_TRANSCRIPT+2),(w+"\n\n").encode(),w.replace("NOEMA-DISCOURSE/0.4","NOEMA-DISCOURSE/0.3").encode()):
   r=run(raw);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertEqual(r.stderr,b"Invalid or incompatible dependency guard input\n")
if __name__=="__main__":unittest.main()
