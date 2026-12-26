import copy,hashlib,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import patch
import drt_carrier as q
import freeze_drt_mutations as m
HERE=Path(__file__).parent;GOLD=HERE.parent/"b11-canonical-01/author-canonical-case.json"
class DRTTests(unittest.TestCase):
 def setUp(self):
  self.raw=(HERE/"author-drt.json").read_bytes();self.g=json.loads(self.raw)
  self.expected=q.cp.normalized(json.loads(GOLD.read_bytes()))
  self.inventory=json.loads((HERE/"drt-mutation-inventory.json").read_bytes())["cases"]
 def test_author_pins_regeneration_and_full_projection(self):
  self.assertEqual(hashlib.sha256(self.raw).hexdigest(),m.AUTHOR_SHA)
  self.assertEqual(hashlib.sha256(GOLD.read_bytes()).hexdigest(),"c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043")
  self.assertEqual(hashlib.sha256((HERE/"DRT-SPECIFICATION.md").read_bytes()).hexdigest(),"923852bde3efd791640032ca2fc2d410c8b94dfd7f592161ee8fb54f9d07d920")
  self.assertEqual(hashlib.sha256((HERE/"author-trace-targets.json").read_bytes()).hexdigest(),"64d981000ff7b4b49e9dcd182b76d0670ce0eff38ece5f9d57c4a072247c3727")
  self.assertEqual(hashlib.sha256((HERE/"drt-mutation-inventory.json").read_bytes()).hexdigest(),"9433728b22d07209b7d85409f73bf02dab9cce2fc5f01498097cf7835f039174")
  regen=subprocess.run([sys.executable,str(HERE/"author_drt.py"),str(GOLD)],capture_output=True,check=True)
  self.assertEqual(regen.stdout,self.raw)
  doc,t=q.project_drt(self.raw);self.assertEqual(doc,self.expected);self.assertEqual(len(t["records"]),75);self.assertEqual(t["carrier_sha256"],m.AUTHOR_SHA)
  self.assertTrue(q.check_drt(self.raw)["accepted"])
 def test_frozen_mutation_exact_bytes_and_stages(self):
  n=bad=0;counts={}
  for c in self.inventory:
   with self.subTest(case=c["name"]):
    raw=m.mutate(self.g,c["operation"]);self.assertEqual(hashlib.sha256(raw).hexdigest(),c["input_sha256"]);self.assertEqual(len(raw),c["input_bytes"])
    out=q.check_drt(raw);self.assertEqual(out["accepted"],c["accepted"]);self.assertFalse(out["authorization_established"])
    stage=c["required_failed_stage"]
    if c["accepted"]:self.assertEqual(out["carrier_trace"],"LOCAL_RESOLVED");self.assertTrue(all(v=="PASS"for v in out["canonical"]["stages"].values()));n+=1
    else:
     counts[stage]=counts.get(stage,0)+1;bad+=1
     if stage.startswith("canonical_"):self.assertEqual(out["carrier_trace"],"LOCAL_RESOLVED");self.assertEqual(out["canonical"]["stages"][stage[len("canonical_"):]],"FAIL")
     else:self.assertEqual(out["carrier_stages"][stage],"FAIL");self.assertEqual(out["carrier_trace"],"NOT_EVALUATED");self.assertIsNone(out["canonical"])
  self.assertEqual((n,bad),(2,75));self.assertEqual(counts,dict(canonical_positive_completeness=38,mapping=12,identity=6,canonical_roles=6,structural=6,chain=5,canonical_source_origins=2))
 def test_actual_trace_all_referents_conditions_ordered_chain(self):
  _,t=q.project_drt(self.raw);records=t["records"]
  expected=json.loads((HERE/"author-trace-targets.json").read_bytes());self.assertEqual(len(expected),9)
  for k,v in expected.items():self.assertEqual(records[k],v)
  scopes=[self.g["header"],*self.g["updates"]];refs={r["canonical_key"]:(s,r)for s in scopes for r in s["referents"]};all_conditions=[]
  for key,tr in records.items():
   s,r=refs[key];own=[c for c in s["conditions"]if c["args"][0]=={"ref":r["id"]}]
   readings={c["args"][1]["ref"]for c in own if c["predicate"]=="reading-member"}
   nested=[c for c in s["conditions"]if c["args"][0].get("ref")in readings];used=own+nested
   target={a["ref"]for c in used for a in c["args"]if "ref"in a};src={c["args"][1]["ref"]for c in own if c["predicate"]in("object-origin","fact-source")}
   self.assertEqual(tr,dict(record_referent=r["id"],scope_id=s["id"],referent_ids=sorted(target|{r["id"]}),condition_ids=sorted(c["id"]for c in used),source_referent_ids=sorted(src)))
   all_conditions+=tr["condition_ids"]
  self.assertEqual(len(all_conditions),190);self.assertEqual(set(all_conditions),{c["id"]for s in scopes for c in s["conditions"]})
  self.assertEqual({i for tr in records.values()for i in tr["referent_ids"]},{r["id"]for s in scopes for r in s["referents"]})
  self.assertEqual(t["header_id"],scopes[0]["id"]);self.assertEqual(t["chain"],[{k:s[k]for k in("id","parent","turn_ref","speaker_ref")}for s in scopes[1:]])
 def test_local_rename_and_trace_replay_not_update_reorder(self):
  d,t=q.project_drt(self.raw);raw=m.mutate(self.g,{"kind":"rename_permute"});d2,t2=q.project_drt(raw)
  self.assertEqual(d,d2);self.assertNotEqual(t,t2);self.assertTrue(q.replay_trace(raw,d2,t2));self.assertTrue(q.replay_trace(self.raw,d,t))
  with self.assertRaises(q.Invalid):q.replay_trace(raw,d,t)
  bad=copy.deepcopy(t);bad["chain"].reverse()
  with self.assertRaises(q.Invalid):q.replay_trace(self.raw,d,bad)
  with self.assertRaises(q.Invalid):q.project_drt(m.mutate(self.g,{"kind":"swap_updates","indices":[1,2]}))
 def test_no_gold_lookup_while_projecting_wrong_valid_roles_actual(self):
  with patch.object(q.cp,"load_gold",side_effect=RuntimeError("gold not accessible")):
   d,t=q.project_drt(self.raw);self.assertEqual(d,self.expected)
   with self.assertRaises(RuntimeError):q.check_drt(self.raw)
  c=next(c for c in self.inventory if c["name"]=="wrong_d16_proposition")
  raw=m.mutate(self.g,c["operation"]);d,t=q.project_drt(raw)
  f=next(f for f in d["facts"]if f["fact_id"]=="B11:fact:recorded-scope-limit")
  self.assertEqual(f["arguments"]["proposition"],"P1");self.assertEqual(q.check_drt(raw)["canonical"]["stages"]["roles"],"FAIL")
 def test_fact_omission_no_fill_and_source_distinction(self):
  c=next(c for c in self.inventory if c["name"]=="missing_fact:B11:fact:recorded-scope-limit")
  raw=m.mutate(self.g,c["operation"]);b=q.projection_bundle(raw)
  self.assertNotIn("B11:fact:recorded-scope-limit",{f["fact_id"]for f in b["projection"]["facts"]})
  self.assertEqual(q.check_drt(raw)["carrier_trace"],"LOCAL_RESOLVED");self.assertFalse(b["canonical"]["accepted"])
  c=next(c for c in self.inventory if c["name"]=="wrong_valid_annotation")
  raw=m.mutate(self.g,c["operation"]);d,t=q.project_drt(raw)
  f=next(f for f in d["facts"]if f["fact_id"]=="B11:fact:independent-check-absent")
  self.assertEqual(f["source"],{"kind":"annotation","annotation_id":"B11:plural-gold-v0.1"})
  self.assertEqual(q.check_drt(raw)["canonical"]["stages"]["source_origins"],"FAIL")
 def test_cli_malformed_and_actual_bundle(self):
  cli=HERE/"drt_cli.py"
  def run(cmd,raw):return subprocess.run([sys.executable,str(cli),cmd],input=raw,capture_output=True,check=False)
  r=run("check",self.raw);self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)["trace_summary"]["covered_conditions"],190)
  r=run("project",self.raw);self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout),q.projection_bundle(self.raw))
  for raw in(b"\xff",b'{"profile":"x","profile":"y"}',b'{"x":Infinity}',b" "*1000001,b"["*17+b"0"+b"]"*17):
   r=run("check",raw);self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)["carrier_stages"]["structural"],"FAIL")
   r=run("project",raw);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertNotIn(b"Traceback",r.stderr)
if __name__=="__main__":unittest.main()
