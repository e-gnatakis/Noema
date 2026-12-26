import copy,hashlib,json,random,subprocess,sys,unittest
from pathlib import Path
import causal_discourse as q
import freeze_causal_vectors as b
HERE=Path(__file__).parent
F=json.loads((HERE/"causal-vectors.json").read_text())
class CausalTests(unittest.TestCase):
 def test_original_frozen_labels_state_and_roundtrip(self):
  self.assertEqual(hashlib.sha256((HERE/"causal-vectors.json").read_bytes()).hexdigest(),"282616e13c8e5405e476f8dc491e0ec2606643d42651e0861187ad25520fdef8")
  self.assertEqual(hashlib.sha256((HERE/"SPECIFICATION.md").read_bytes()).hexdigest(),F["spec_sha256"])
  self.assertEqual(hashlib.sha256((HERE/"grammar-author-cases.json").read_bytes()).hexdigest(),F["author_sha256"])
  n=bad=0
  for c in F["cases"]:
   with self.subTest(case=c["name"]):
    if not c["valid"]:
     with self.assertRaises(ValueError):q.decode_transcript(c["transcript"])
     bad+=1;continue
    d=q.decode_transcript(c["transcript"]);s=q.inspect_transcript(c["transcript"]);e=c["expect"]
    actual=dict(causal={r["id"]:r.get("statement",r.get("query"))for r in d["records"]if q._is_causal(r)},**{k:s[k]for k in e if k!="causal"})
    self.assertEqual(actual,e);self.assertEqual(q.encode_transcript(d),c["transcript"])
    for p in (q.project_previous,q.project_event,q.project_quantity,q.project_legacy):
     with self.assertRaises(ValueError):p(c["transcript"])
    n+=1
  self.assertEqual((n,bad),(14,34))
 def test_previous_48_stance_vectors_exact_projection(self):
  x=json.loads((HERE.parent/"discourse-04/stance-vectors.json").read_text());n=bad=0
  for c in x["cases"]:
   old=c["transcript"];new=old.replace(q.previous.PROFILE,q.PROFILE,1)
   if not c["valid"]:
    with self.assertRaises(ValueError):q.decode_transcript(new)
    bad+=1;continue
   self.assertEqual(q.decode_transcript(new),dict(q.previous.decode_transcript(old),profile=q.PROFILE))
   s=q.inspect_transcript(new);self.assertEqual(s,dict(q.previous.inspect_transcript(old),profile=q.PROFILE));self.assertNotIn("causal_endpoint_states",s)
   self.assertEqual(q.encode_transcript(q.decode_transcript(new)),new);self.assertEqual(q.project_previous(new),old)
   n+=1
  self.assertEqual((n,bad),(14,34))
 def test_previous_event_47_and_historical_transition(self):
  x=json.loads((HERE.parent/"discourse-03/event-vectors.json").read_text());n=bad=transition=0
  for c in x["cases"]:
   old=c["transcript"]
   if old.startswith("(hello "+q.previous.PROFILE+" "):
    self.assertEqual(c["name"],"unknown_header_version");self.assertFalse(c["valid"])
    with self.assertRaises(ValueError):q.events.decode_transcript(old)
    with self.assertRaises(ValueError):q.decode_transcript(old)
    new=old.replace(q.previous.PROFILE,q.PROFILE,1)
    self.assertEqual(q.project_previous(new),old)
    self.assertEqual(q.project_event(new),old.replace(q.previous.PROFILE,q.events.PROFILE,1))
    transition+=1;continue
   new=old.replace(q.events.PROFILE,q.PROFILE,1)
   if not c["valid"]:
    with self.assertRaises(ValueError):q.decode_transcript(new)
    bad+=1;continue
   self.assertEqual(q.decode_transcript(new),dict(q.events.decode_transcript(old),profile=q.PROFILE))
   self.assertEqual(q.inspect_transcript(new),dict(q.events.inspect_transcript(old),profile=q.PROFILE))
   self.assertEqual(q.project_event(new),old);self.assertEqual(q.encode_transcript(q.decode_transcript(new)),new);n+=1
  self.assertEqual((n,bad,transition),(12,35,1))
 def test_quantity_44_and_legacy_63(self):
  for p,name,project,expected in [(q.events.previous,"discourse-02/quantity-vectors.json",q.project_quantity,(14,30)),(q.legacy,"discourse-01/discourse-vectors.json",q.project_legacy,(19,44))]:
   f=json.loads((HERE.parent/name).read_text());n=bad=0
   for c in f["cases"]:
    old=c["transcript"];raw=old.replace(p.PROFILE,q.PROFILE,1);valid=c.get("reference_valid",c.get("valid"))
    if not valid:
     with self.assertRaises(ValueError):q.decode_transcript(raw)
     bad+=1;continue
    self.assertEqual(q.decode_transcript(raw),dict(p.decode_transcript(old),profile=q.PROFILE));self.assertEqual(q.inspect_transcript(raw),dict(p.inspect_transcript(old),profile=q.PROFILE))
    self.assertEqual(project(raw),old);self.assertEqual(q.encode_transcript(q.decode_transcript(raw)),raw);n+=1
   self.assertEqual((n,bad),expected)
 def test_no_inferred_causal_transitivity_or_event_identity(self):
  third=b.B.replace("claim c2","claim c4").replace("changed output","cooled sample")
  second=b.D.replace("claim c3","claim c5").replace("causal c1 c2","causal c2 c4").replace("deny","affirm")
  first=b.D.replace("deny","affirm")
  w=b.wire(b.A,b.B,third,first,second,"(open q1 a s1 (causal c1 c4) unknown_evidence)")
  s=q.inspect_transcript(w);self.assertEqual(s["open_states"],{"q1":"unresolved"});self.assertEqual(s["conflict_states"],{});self.assertEqual(s["claim_states"],dict.fromkeys(("c1","c2","c4","c3","c5"),"active"));self.assertFalse(s["authorization_established"])
 def test_actual_relation_history_and_reversed_correction(self):
  other=b.D.replace("claim c3","claim c4").replace("deny","affirm")
  good=b.wire(b.A,b.B,b.D,b.Q,"(answer a1 b q1 c3)",other,"(correct r1 a Reporter c3 c4 (evidence e1))")
  self.assertEqual(q.inspect_transcript(good)["open_states"],{"q1":"stale"})
  self.assertEqual(q.inspect_transcript(good+"\n(answer a2 b q1 c4)")["open_states"],{"q1":"resolved"})
  with self.assertRaises(ValueError):q.decode_transcript(good.replace("(causal c1 c2 affirm)","(causal c2 c1 affirm)"))
 def test_normalized_bad_fields_and_exact_refs(self):
  d=q.decode_transcript(b.wire(b.A,b.B,b.D))
  for edit in [lambda s:s.update(cause_claim="c2"),lambda s:s.update(cause_claim="e1"),lambda s:s.update(effect_claim="missing"),lambda s:s.update(polarity=True),lambda s:s.update(probability=.5),lambda s:s.update(kind="cause")]:
   c=copy.deepcopy(d);edit(c["records"][-1]["statement"])
   with self.assertRaises(ValueError):q.encode_transcript(c)
 def test_60_deterministic_exact_historical_modes(self):
  rng=random.Random(501)
  for _ in range(60):
   a=b.A;replacement=b.A.replace("claim c1","claim c4").replace("affirm","deny")
   corr="(correct r1 a Author c1 c4 (evidence e1))"
   d=b.D.replace("alleged",rng.choice(("observed","reported","alleged"))).replace("certain",rng.choice(("certain","uncertain"))).replace("deny",rng.choice(("affirm","deny")))
   w=b.wire(a,b.B,replacement,corr,d)if rng.randrange(2)else b.wire(a,b.B,d,replacement,corr)
   s=q.inspect_transcript(w);self.assertEqual(s["causal_endpoint_states"],{"c3":{"cause":"superseded","effect":"active"}});self.assertEqual(s["successors"],{"c1":"c4"})
   self.assertEqual(q.encode_transcript(q.decode_transcript(w)),w);self.assertFalse(s["authorization_established"])
 def test_cli_malformed_and_legacy_chain(self):
  cli=HERE/"causal_cli.py";w=b.wire(b.A,b.B,b.D)
  def run(cmd,raw):return subprocess.run([sys.executable,str(cli),cmd],input=raw,capture_output=True,check=False)
  r=run("both",(w+"\n").encode());self.assertEqual(r.returncode,0);d=json.loads(r.stdout);self.assertEqual(d["normalized"],q.decode_transcript(w))
  r=run("encode",json.dumps(d["normalized"]).encode());self.assertEqual(r.returncode,0);self.assertEqual(r.stdout.decode(),w+"\n")
  base=b.wire();r=run("project01",base.encode());self.assertEqual(r.returncode,0);self.assertEqual(r.stdout.decode(),base.replace(q.PROFILE,q.legacy.PROFILE)+"\n")
  for cmd,raw in [("project04",w.encode()),("project03",w.encode()),("project02",w.encode()),("project01",w.encode()),("decode",b"\xff"),("decode",b"x"*(q.MAX_TRANSCRIPT+2)),("decode",(w+"\n\n").encode()),("encode",b'{"profile":"x","profile":"y"}'),("encode",b'{"profile":"\\ud800"}')]:
   r=run(cmd,raw);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertEqual(r.stderr,b"Invalid or incompatible causal discourse\n")
if __name__=="__main__":unittest.main()
