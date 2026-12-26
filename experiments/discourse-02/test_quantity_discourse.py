import copy,hashlib,json,random,subprocess,sys,unittest
from fractions import Fraction
from pathlib import Path
import quantity_discourse as q
HERE=Path(__file__).parent
F=json.loads((HERE/"quantity-vectors.json").read_text())
H="(hello NOEMA-DISCOURSE/0.2 demo a b)"
S="(scope s1 b sample test)"
E="(source e1 b https://example.org/study)"
def claim(i,n,d,unc="(uncertainty not-stated)",actor="Lab",mode="reported",cert="certain",unit="g"):
 return f"(claim {i} b {actor} {mode} s1 {cert} (quantity metric subject (rational {n} {d}) {unit} {unc}) (evidence e1))"
def wire(*r):return "\n".join((H,S,E,*r))
class QuantityTests(unittest.TestCase):
 def test_frozen_labels_statements_ledger_and_exact_roundtrip(self):
  self.assertEqual(hashlib.sha256((HERE/"quantity-vectors.json").read_bytes()).hexdigest(),"f93f4fecaf89851968dba978679cd1b8d2172cb5d36c0aad239206e5f769e799")
  self.assertEqual(hashlib.sha256((HERE/"SPECIFICATION.md").read_bytes()).hexdigest(),F["spec_sha256"])
  accepted=rejected=0
  for x in F["cases"]:
   with self.subTest(case=x["name"]):
    if not x["valid"]:
     with self.assertRaises(ValueError):q.decode_transcript(x["transcript"])
     rejected+=1;continue
    d=q.decode_transcript(x["transcript"]);s=q.inspect_transcript(x["transcript"])
    expected=x["expect"];actual=dict(quantity_statements={r["id"]:r["statement"]for r in d["records"]if r["type"]=="claim"and r["statement"]["kind"]=="quantity"},**{k:s[k]for k in expected if k!="quantity_statements"})
    self.assertEqual(actual,expected);self.assertEqual(q.encode_transcript(d),x["transcript"])
    with self.assertRaises(ValueError):q.project_legacy(x["transcript"])
    # The unmodified /0.1 reference also refuses native quantity even with a
    # syntactically valid old header.
    with self.assertRaises(ValueError):q.legacy.decode_transcript(x["transcript"].replace(q.PROFILE,q.legacy.PROFILE,1))
    accepted+=1
  self.assertEqual((accepted,rejected),(14,30))
 def test_all_frozen_legacy_cases_project_without_data_change(self):
  f=json.loads((HERE.parent/"discourse-01/discourse-vectors.json").read_text());accepted=rejected=0
  for x in f["cases"]:
   old=x["transcript"];new=old.replace(q.legacy.PROFILE,q.PROFILE,1)
   if not x["reference_valid"]:
    with self.assertRaises(ValueError):q.decode_transcript(new)
    rejected+=1;continue
   self.assertEqual(q.decode_transcript(new),dict(x["normalized"],profile=q.PROFILE))
   self.assertEqual(q.inspect_transcript(new),dict(x["state"],profile=q.PROFILE))
   self.assertEqual(q.encode_transcript(q.decode_transcript(new)),new)
   self.assertEqual(q.project_legacy(new),old)
   with self.assertRaises(ValueError):q.decode_transcript(old)
   accepted+=1
  self.assertEqual((accepted,rejected),(19,44))
 def test_mixed_legacy_claims_and_quantity_query_state(self):
  x=wire("(claim a1 b Lab observed s1 certain (count checks 2 2 tests) (evidence e1))",
         "(claim a2 b Lab reported s1 certain (fact present sample deny) (evidence e1))",
         "(depend d1 b s1 checks all-pass a1)","(depend d2 b s1 sample affirm a2)",
         "(open q1 b s1 (quantity metric subject g) unknown_evidence)",claim("c1",1,2,"(uncertainty unknown)"),"(answer a3 a q1 c1)","(depend d3 a s1 report resolved q1)")
  s=q.inspect_transcript(x);self.assertEqual(s["dependency_states"],{"d1":"met","d2":"unmet","d3":"met"});self.assertFalse(s["authorization_established"])
  self.assertEqual(q.encode_transcript(q.decode_transcript(x)),x)
  with self.assertRaises(ValueError):q.project_legacy(x)
 def test_quantity_query_alone_is_not_projectable(self):
  x=wire("(open q1 b s1 (quantity metric subject g) clarify_scope)","(depend d1 a s1 report resolved q1)")
  self.assertEqual(q.inspect_transcript(x)["dependency_states"],{"d1":"unknown"})
  with self.assertRaises(ValueError):q.project_legacy(x)
 def test_uncertain_wrong_unit_actor_and_cross_kind_rejected(self):
  for x in [
   wire(claim("c1",1,2,cert="uncertain"),"(open q1 b s1 (quantity metric subject g) unknown_evidence)","(answer a1 b q1 c1)"),
   wire(claim("c1",1,2,unit="kg"),"(open q1 b s1 (quantity metric subject g) unknown_evidence)","(answer a1 b q1 c1)"),
   wire(claim("c1",1,2),claim("c2",2,3),"(correct r1 a Other c1 c2 (evidence e1))"),
   wire(claim("c1",1,2),"(withdraw w1 a Other c1 (evidence e1))"),
   wire(claim("c1",1,2),"(claim c2 b Lab reported s1 certain (fact metric subject affirm) (evidence e1))","(correct r1 a Lab c1 c2 (evidence e1))"),
   wire(claim("c1",1,2),claim("c2",1,2),"(correct r1 a Lab c1 c2 (evidence e1))"),
   wire(claim("c1",1,2).replace("(evidence e1)","(evidence e1 e1)"))
  ]:
   with self.assertRaises(ValueError):q.decode_transcript(x)
 def test_historical_quantity_conflict_after_withdrawal(self):
  x=wire(claim("c1",1,2),claim("c2",2,3),"(conflict f1 a c1 c2)","(open q1 a s1 (quantity metric subject g) unknown_evidence)","(answer a1 b q1 c2)","(depend d1 a s1 report resolved q1)","(withdraw w1 a Lab c2 (evidence e1))")
  s=q.inspect_transcript(x);self.assertEqual(s["conflict_states"],{"f1":"historical"});self.assertEqual(s["open_states"],{"q1":"stale"});self.assertEqual(s["dependency_states"],{"d1":"unknown"})
 def test_false_uncertainty_or_numeric_coercion_rejected_on_encode(self):
  good=q.decode_transcript(wire(claim("c1",1,2)))
  for mutation in [
   lambda s:s["value"].update(numerator=1),lambda s:s["value"].update(denominator="02"),
   lambda s:s["value"].update(numerator="+1"),lambda s:s.update(uncertainty={"kind":"not-stated","sigma":0}),
   lambda s:s.update(uncertainty={"kind":"containing-range","lower":{"numerator":"2","denominator":"1"},"upper":{"numerator":"3","denominator":"1"}}),
   lambda s:s.update(unit=""),lambda s:s.update(extra="x")
  ]:
   d=copy.deepcopy(good);mutation(d["records"][-1]["statement"])
   with self.assertRaises(ValueError):q.encode_transcript(d)
 def test_exact_fraction_order_independent_of_binary64(self):
  rng=random.Random(49250)
  for _ in range(100):
   vals=sorted(Fraction(rng.randrange(-10**17,10**17),rng.randrange(1,10**17))for _ in range(3));lo,c,hi=vals
   unc=f"(uncertainty containing-range (rational {lo.numerator} {lo.denominator}) (rational {hi.numerator} {hi.denominator}))"
   x=wire(claim("c1",c.numerator,c.denominator,unc));self.assertEqual(q.encode_transcript(q.decode_transcript(x)),x)
   # Distinct values almost surely; when equal do not turn a degenerate range
   # into an alleged invalid control.
   if lo<hi:
    wrong=f"(uncertainty containing-range (rational {hi.numerator} {hi.denominator}) (rational {lo.numerator} {lo.denominator}))"
    with self.assertRaises(ValueError):q.decode_transcript(wire(claim("c1",c.numerator,c.denominator,wrong)))
 def test_actual_sourced_case_retains_reported_actor_and_exact_provenance(self):
  x=next(x for x in F["cases"]if x["name"]=="palmer_pinned_report");d=q.decode_transcript(x["transcript"]);r=d["records"][-1]
  self.assertEqual((r["speaker"],r["actor"],r["mode"],r["scope"],r["evidence"]),("b","Library","reported","s1",["e1"]))
  self.assertEqual(r["statement"]["value"],{"numerator":"49250","denominator":"73"});self.assertEqual(r["statement"]["uncertainty"],{"kind":"not-stated"})
  self.assertTrue(d["records"][1]["url"].endswith("/1efe8a604721ebebbf52550a5b05a233077bb992/data/palmer-penguins/result.json"))
 def test_cli_malformed_utf8_duplicates_limit_and_projection(self):
  cli=HERE/"quantity_cli.py";x=wire(claim("c1",1,2))
  def run(cmd,b):return subprocess.run([sys.executable,str(cli),cmd],input=b,capture_output=True,check=False)
  r=run("both",(x+"\n").encode());self.assertEqual(r.returncode,0);d=json.loads(r.stdout);self.assertEqual(d["normalized"],q.decode_transcript(x))
  r=run("encode",json.dumps(d["normalized"]).encode());self.assertEqual(r.returncode,0);self.assertEqual(r.stdout.decode(),x+"\n")
  for cmd,b in [("project",x.encode()),("decode",b"\xff"),("decode",b"x"*(q.MAX_TRANSCRIPT+2)),("decode",(x+"\n\n").encode()),("encode",b'{"profile":"x","profile":"y"}'),("encode",b'{"profile":"\\ud800"}')]:
   r=run(cmd,b);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertEqual(r.stderr,b"Invalid or incompatible quantity discourse\n")
if __name__=="__main__":unittest.main()
