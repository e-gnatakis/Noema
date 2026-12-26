import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from projection_gate import check, PROFILE

HERE=Path(__file__).resolve().parent
def enc(x): return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
def digest(raw):return hashlib.sha256(raw).hexdigest()

def fixture(task="review-1"):
    projection={"decision":"READY_FOR_REVIEW","merge_authorized":False,
        "scientific_truth_established":False,
        "pins":{"review_head":"a"*40,"validation_run":101},
        "gate_context":{"review_pass":True,"source_identity_authenticated":False},
        "claims":[{"id":"c1","actor":"reviewer","mode":"reported","certainty":"certain",
          "scope":{"dimension":"head","target":"fixture-1"},"predicate":"checks",
          "subject":"review","polarity":"affirm","evidence":["https://example.org/report"]}]}
    raw=enc({"profile":PROFILE,"task_id":task,"expected_projection":projection})
    h=digest(raw); reply={"request":{"task_id":task,"contract_sha256":h},"projection":projection}
    return raw,h,reply

class GateTests(unittest.TestCase):
    def setUp(self):self.c,self.h,self.r=fixture()
    def test_exact_bound(self):
        r=check(enc(self.r),self.c,self.h)
        self.assertEqual(r["status"],"BOUND_MATCH")
        self.assertTrue(all(r[k] for k in ("contract_pin_matched","request_binding_matched","schema_valid","projection_match")))
        self.assertTrue(all(r[k] is False for k in ("authorization_established","producer_authenticated","truth_verified")))
    def test_same_projection_stale_job(self):
        newc,newh,newr=fixture("review-2")
        self.assertEqual(newr["projection"],self.r["projection"])
        self.assertEqual(check(enc(self.r),newc,newh)["reason"],"REQUEST_BINDING_MISMATCH")
        self.assertEqual(check(enc(newr),newc,newh)["status"],"BOUND_MATCH")
    def test_coordinated_contract_substitution(self):
        c=json.loads(self.c);c["expected_projection"]["pins"]["review_head"]="b"*40
        raw=enc(c);r={"request":dict(self.r["request"],contract_sha256=digest(raw)),"projection":c["expected_projection"]}
        with patch("projection_gate.strict",side_effect=AssertionError("parsed before trusted pin")):
            out=check(enc(r),raw,self.h)
        self.assertEqual(out["reason"],"CONTRACT_PIN_MISMATCH")
        self.assertFalse(out["contract_pin_matched"])
    def test_stale_head_pin_and_other_well_formed_changes(self):
        for mut in (
            lambda p:p["pins"].update(review_head="b"*40),
            lambda p:p["pins"].update(validation_run=True),
            lambda p:p["gate_context"].update(review_pass=1),
            lambda p:p["claims"][0].update(polarity="deny"),
            lambda p:p["claims"][0].update(evidence=["https://example.org/other"]),
            lambda p:p.update(decision="HOLD_CURRENT_HEAD_GATE")):
            r=copy.deepcopy(self.r);mut(r["projection"])
            with self.subTest(mut=mut):
                out=check(enc(r),self.c,self.h)
                self.assertEqual(out["reason"],"EXACT_PROJECTION_MISMATCH")
                self.assertTrue(out["schema_valid"]);self.assertFalse(out["projection_match"])
    def test_authority_must_be_literal_false(self):
        for key in ("merge_authorized","scientific_truth_established"):
            for value in (True,0,"false",None):
                r=copy.deepcopy(self.r);r["projection"][key]=value
                self.assertEqual(check(enc(r),self.c,self.h)["reason"],"AUTHORITY_FLAGS")
        r=copy.deepcopy(self.r);r["projection"]["gate_context"]["source_identity_authenticated"]=True
        self.assertEqual(check(enc(r),self.c,self.h)["reason"],"AUTHORITY_FLAGS")
    def test_historical_no_silent_fallback(self):
        old=enc(self.r["projection"])
        self.assertEqual(check(old,self.c,self.h)["status"],"REFUSE")
        out=check(old,self.c,self.h,legacy=True)
        self.assertEqual(out["status"],"HISTORICAL_MATCH_UNBOUND")
        self.assertFalse(out["request_binding_matched"]);self.assertTrue(out["projection_match"])
        self.assertEqual(check(enc(self.r),self.c,self.h,legacy=True)["status"],"REFUSE")
    def test_literal_enum_not_normalized(self):
        r=copy.deepcopy(self.r);r["projection"]["claims"][0]["polarity"]="affirms"
        self.assertEqual(check(enc(r),self.c,self.h)["reason"],"POLARITY_ENUM")
    def test_malformed_and_duplicate(self):
        for raw in (b'{',b'{"request":{},"request":{}}',b'['*20+b']'*20,
                    b'{"a":1.0}',b'x'*65537,b'\xff'):
            self.assertEqual(check(raw,self.c,self.h)["reason"],"INVALID_REPLY_JSON")
        self.assertEqual(check(enc(self.r),self.c+b" ",self.h)["reason"],"CONTRACT_PIN_MISMATCH")
        self.assertEqual(check(enc(self.r),self.c,"F"*64)["reason"],"INVALID_EXPECTED_CONTRACT_PIN")
    def test_cli_separate_trust_parameter_and_nonzero_legacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"contract.json";p.write_bytes(self.c)
            cmd=[sys.executable,"-B",str(HERE/"projection_gate.py"),"--contract",str(p),
                 "--expected-contract-sha256",self.h]
            a=subprocess.run(cmd,input=enc(self.r),capture_output=True)
            b=subprocess.run(cmd+["--legacy-audit"],input=enc(self.r["projection"]),capture_output=True)
            c=subprocess.run(cmd,input=enc(self.r["projection"]),capture_output=True)
            self.assertEqual((a.returncode,b.returncode,c.returncode),(0,3,2))
            self.assertEqual(json.loads(a.stdout)["status"],"BOUND_MATCH")
            self.assertEqual(json.loads(b.stdout)["status"],"HISTORICAL_MATCH_UNBOUND")
            self.assertEqual(json.loads(c.stdout)["status"],"REFUSE")
if __name__=="__main__":unittest.main()
