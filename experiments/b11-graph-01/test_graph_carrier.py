import copy,hashlib,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import patch
import graph_carrier as q
import freeze_graph_mutations as m
HERE=Path(__file__).parent
GOLD=HERE.parent/"b11-canonical-01/author-canonical-case.json"
INVENTORY_SHA="60efaf5f4e1ef73838ad8e36d4adb48dd98504643194c805e14005c25b8ae73d"
TRACE_SHA="2f4d2a3cb9ca416f32877d0d3d30eb0840a420b39f141343ee5bda4810440fdb"
class GraphTests(unittest.TestCase):
 def setUp(self):
  self.raw=(HERE/"author-graph.json").read_bytes();self.g=json.loads(self.raw)
  self.expected=q.cp.normalized(json.loads(GOLD.read_bytes()))
  self.inventory=json.loads((HERE/"graph-mutation-inventory.json").read_bytes())["cases"]
 def test_author_pins_regeneration_and_full_projection(self):
  self.assertEqual(hashlib.sha256(self.raw).hexdigest(),m.GRAPH_SHA)
  self.assertEqual(hashlib.sha256(GOLD.read_bytes()).hexdigest(),"c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043")
  self.assertEqual(hashlib.sha256((HERE/"GRAPH-SPECIFICATION.md").read_bytes()).hexdigest(),"f63c8c292ad1af461b8b9c6fd37e4252bd9f3525d847ba10f27e6df7ab35f3e6")
  self.assertEqual(hashlib.sha256((HERE/"author-trace-targets.json").read_bytes()).hexdigest(),TRACE_SHA)
  self.assertEqual(hashlib.sha256((HERE/"graph-mutation-inventory.json").read_bytes()).hexdigest(),INVENTORY_SHA)
  regen=subprocess.run([sys.executable,str(HERE/"author_graph.py"),str(GOLD)],capture_output=True,check=True)
  self.assertEqual(regen.stdout,self.raw)
  doc,trace=q.project_graph(self.raw);self.assertEqual(doc,self.expected)
  self.assertEqual(len(trace["records"]),75);self.assertEqual(trace["graph_sha256"],m.GRAPH_SHA)
  self.assertTrue(q.check_graph(self.raw)["accepted"])
 def test_frozen_mutation_exact_bytes_and_stages(self):
  n=bad=0;counts={}
  for c in self.inventory:
   with self.subTest(case=c["name"]):
    raw=m.mutate(self.g,c["operation"]);self.assertEqual(hashlib.sha256(raw).hexdigest(),c["input_sha256"]);self.assertEqual(len(raw),c["input_bytes"])
    out=q.check_graph(raw);self.assertEqual(out["accepted"],c["accepted"]);self.assertFalse(out["authorization_established"])
    stage=c["required_failed_stage"]
    if c["accepted"]:self.assertEqual(out["carrier_trace"],"LOCAL_RESOLVED");self.assertTrue(all(v=="PASS"for v in out["canonical"]["stages"].values()));n+=1
    else:
     counts[stage]=counts.get(stage,0)+1;bad+=1
     if stage.startswith("canonical_"):self.assertEqual(out["carrier_trace"],"LOCAL_RESOLVED");self.assertEqual(out["canonical"]["stages"][stage[len("canonical_"):]],"FAIL")
     else:self.assertEqual(out["graph_stages"][stage],"FAIL");self.assertEqual(out["carrier_trace"],"NOT_EVALUATED");self.assertIsNone(out["canonical"])
  self.assertEqual((n,bad),(2,80));self.assertEqual(counts,dict(canonical_positive_completeness=38,mapping=20,identity=7,canonical_roles=6,structural=5,canonical_source_origins=2,canonical_identity=1,canonical_current_use=1))
 def test_actual_trace_all_nodes_edges_and_independent_targets(self):
  _,trace=q.project_graph(self.raw);records=trace["records"]
  expected=json.loads((HERE/"author-trace-targets.json").read_bytes());self.assertEqual(len(expected),9)
  for k,v in expected.items():self.assertEqual(records[k],v)
  # Independent direct graph path derivation for all record IDs.
  byid={n["id"]:n for n in self.g["nodes"]};bykey={n["canonical_key"]:n for n in self.g["nodes"]};all_edges=[]
  for key,tr in records.items():
   n=bykey[key];out=[e for e in self.g["edges"]if e["from"]==n["id"]]
   owned=[e["to"]for e in out if e["kind"]=="role"and e["role"]=="readings"]
   nested=[e for e in self.g["edges"]if e["from"]in owned];used=out+nested
   targets={e["to"]for e in used};src={e["to"]for e in out if e["kind"]in ("object_origin","fact_source")}
   self.assertEqual(tr,dict(record_node=n["id"],node_ids=sorted(targets|{n["id"]}),edge_ids=sorted(e["id"]for e in used),source_node_ids=sorted(src)))
   all_edges+=tr["edge_ids"]
  self.assertEqual(len(all_edges),266);self.assertEqual(set(all_edges),{e["id"]for e in self.g["edges"]})
  self.assertEqual({i for tr in records.values()for i in tr["node_ids"]},set(byid));self.assertEqual(len(byid),83)
 def test_renamed_local_ids_and_raw_byte_binding(self):
  doc,trace=q.project_graph(self.raw)
  ren=m.mutate(self.g,{"kind":"rename_permute"});d2,t2=q.project_graph(ren)
  self.assertEqual(doc,d2);self.assertNotEqual(trace,t2);self.assertNotEqual(trace["graph_sha256"],t2["graph_sha256"])
  self.assertTrue(q.replay_trace(ren,d2,t2));self.assertTrue(q.replay_trace(self.raw,doc,trace))
  with self.assertRaises(q.GraphInvalid):q.replay_trace(ren,doc,trace)
  bad=copy.deepcopy(trace);bad["records"]["T7"]["edge_ids"].pop()
  with self.assertRaises(q.GraphInvalid):q.replay_trace(self.raw,doc,bad)
  altered=copy.deepcopy(doc);altered["facts"].pop()
  with self.assertRaises(q.GraphInvalid):q.replay_trace(self.raw,altered,trace)
 def test_project_graph_never_uses_canonical_gold_and_wrong_role_propagates(self):
  with patch.object(q.cp,"load_gold",side_effect=RuntimeError("gold not accessible")):
   doc,trace=q.project_graph(self.raw);self.assertEqual(doc,self.expected)
   with self.assertRaises(RuntimeError):q.check_graph(self.raw)
  c=next(c for c in self.inventory if c["name"]=="wrong_scope_limit_proposition")
  changed=m.mutate(self.g,c["operation"]);doc,trace=q.project_graph(changed)
  fact=next(f for f in doc["facts"]if f["fact_id"]=="B11:fact:recorded-scope-limit")
  self.assertEqual(fact["arguments"]["proposition"],"P1")
  self.assertEqual(q.check_graph(changed)["canonical"]["stages"]["roles"],"FAIL")
 def test_fact_omission_no_inferred_fact_and_trace_still_local(self):
  c=next(c for c in self.inventory if c["name"]=="missing_fact:B11:fact:recorded-scope-limit")
  raw=m.mutate(self.g,c["operation"]);bundle=q.projection_bundle(raw)
  self.assertNotIn("B11:fact:recorded-scope-limit",{f["fact_id"]for f in bundle["projection"]["facts"]})
  self.assertNotIn("B11:fact:recorded-scope-limit",bundle["trace"]["records"])
  self.assertEqual(bundle["canonical"]["stages"]["positive_completeness"],"FAIL")
  self.assertEqual(q.check_graph(raw)["carrier_trace"],"LOCAL_RESOLVED")
  self.assertFalse(bundle["canonical"]["accepted"])
 def test_provenance_carrier_resolved_not_correct_source_truth(self):
  c=next(c for c in self.inventory if c["name"]=="fact_source_wrong_valid_turn")
  raw=m.mutate(self.g,c["operation"]);d,t=q.project_graph(raw)
  f=next(f for f in d["facts"]if f["fact_id"]=="B11:fact:recorded-scope-limit")
  self.assertEqual(f["source"],{"kind":"turn","turn_id":"t4"})
  s=q.check_graph(raw);self.assertEqual(s["carrier_trace"],"LOCAL_RESOLVED");self.assertEqual(s["canonical"]["stages"]["source_origins"],"FAIL")
  self.assertEqual(s["canonical"]["carrier_trace"],"NOT_EVALUATED");self.assertFalse(s["accepted"])
 def test_cli_malformed_and_actual_bundle(self):
  cli=HERE/"graph_cli.py"
  def run(cmd,raw):return subprocess.run([sys.executable,str(cli),cmd],input=raw,capture_output=True,check=False)
  r=run("check",self.raw);self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)["trace_summary"]["covered_edges"],266)
  r=run("project",self.raw);self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout),q.projection_bundle(self.raw))
  for raw in (b"\xff",b'{"profile":"x","profile":"y"}',b'{"x":Infinity}',b" "*1000001,b"["*17+b"0"+b"]"*17):
   r=run("check",raw);self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)["graph_stages"]["structural"],"FAIL")
   r=run("project",raw);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertNotIn(b"Traceback",r.stderr)
if __name__=="__main__":unittest.main()
