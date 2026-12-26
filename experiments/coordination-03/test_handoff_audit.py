import json
from pathlib import Path
import unittest
import handoff_benchmark as v1
import handoff_benchmark_v02 as v2
from handoff_audit import audit_run, dependency_manifest, verify_dependency_manifest

def row(case,fmt,t,response):
    return dict(case=case,format=fmt,turn=t,attempts=[dict(response=response,retry_prompt="")])

class AuditTests(unittest.TestCase):
    def test_incomplete_bad_reply_is_retained_and_ineligible(self):
        r=audit_run(v1,[row("build","sx",1,"FALLBACK: unable to encode")])
        self.assertEqual(r["received_turns"],1)
        self.assertFalse(r["complete_matrix"])
        self.assertEqual(r["slots"][0]["explicit_fallbacks"],1)
        self.assertEqual(r["slots"][0]["application_bytes"],len(v1.prompt("build","sx",1).encode())+len("FALLBACK: unable to encode".encode()))
        self.assertFalse(r["eligible_for_primary_semantic_comparison"])

    def test_invalid_prior_turn_and_complete_malformed_matrix(self):
        rows=[row(c,f,t,"nonsense") for c in v2.CASES for f in v2.FORMATS for t in (1,2)]
        r=audit_run(v2,rows)
        self.assertTrue(r["complete_matrix"])
        self.assertFalse(r["eligible_for_primary_semantic_comparison"])
        self.assertEqual(sum("followup_after_invalid_final" in s["violations"]for s in r["slots"]),9)
        self.assertEqual(r["totals"]["final_format_valid"],0)

    def test_shared_clause_and_single_line_rules_audit_without_changing_decoder(self):
        gold=v2.expected("ambiguity",1)
        raw_json=v2.render(gold,"json")
        p=json.loads(raw_json)
        multiline=json.dumps(p,indent=2)
        self.assertTrue(v2.score("ambiguity","json",1,multiline)["valid"])
        r=audit_run(v2,[row("ambiguity","json",1,multiline)])
        self.assertIn("not_single_line",r["slots"][0]["violations"])
        for f in ("sx","json"):
            candidate=dict(gold,limitations=["units ambiguous; Counts: 8/8 | extraneous"])
            raw=v2.render(candidate,f)
            self.assertTrue(v2.score("ambiguity",f,1,raw)["valid"])
            r=audit_run(v2,[row("ambiguity",f,1,raw)])
            self.assertIn("forbidden_clause_delimiter",r["slots"][0]["violations"])

    def test_dependency_manifest_pins_scorer_imports(self):
        m=dependency_manifest()
        self.assertIn("coord_v03.py",m["files"])
        self.assertIn("demo_v03.py",m["files"])
        self.assertTrue(verify_dependency_manifest(m))
        m["files"]["coord_v03.py"]="0"*64
        self.assertFalse(verify_dependency_manifest(m))

if __name__=="__main__":unittest.main()
