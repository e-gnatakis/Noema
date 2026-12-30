import json
import unittest
from unittest.mock import patch
import projection_gate as gate
import line_locator_policy as locator
import two_locator_policy as policy

URLS=("https://example.org/source-one","https://example.org/source-two")
SOURCES=(b"synthetic first line\n",b"synthetic second line\n")

def enc(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()

def make(i, *, polarity="deny", decision="REVIEW_REPORTED", source=None, url=None):
    raw=SOURCES[i] if source is None else source
    url=URLS[i] if url is None else url
    task="pair-task-"+str(i+1)
    fields={"claim_id":"c1","source_url":url,"source_blob_sha1":locator.git_blob_sha1(raw),
            "source_sha256":gate.sha(raw),"line_start":1,"line_end":1,"excerpt_sha256":gate.sha(raw)}
    state=enc({"profile":locator.STATE_PROFILE,**fields})
    projection={"decision":decision,"merge_authorized":False,"scientific_truth_established":False,
                "pins":{"selection":"synthetic-pair","count":2},
                "claims":[{"id":"c1","actor":"synthetic-reporter","mode":"reported","certainty":"certain",
                           "scope":{"dimension":"demo","target":"shared"},"predicate":"asserted",
                           "subject":"synthetic-fact","polarity":polarity,"evidence":list(URLS)}],
                "gate_context":{"evidence_locator":fields}}
    contract=enc({"profile":gate.PROFILE,"task_id":task,"expected_projection":projection})
    pin=gate.sha(contract)
    reply=enc({"request":{"task_id":task,"contract_sha256":pin},"projection":projection})
    return {"reply_raw":reply,"contract_raw":contract,"locator_state_raw":state,"source_raw":raw},(pin,gate.sha(state))

def pair(a,b):
    return (a[0],b[0]),(a[1],b[1])

class TwoLocatorTests(unittest.TestCase):
    def authority_false(self,out):
        for flag in ("authorization_established","producer_authenticated","source_identity_authenticated","truth_verified"):
            self.assertIs(out[flag],False)

    def refused(self,out,why):
        self.assertEqual(out["status"],"REFUSE")
        self.assertEqual(out["reason"],why)
        self.authority_false(out)

    def test_exact_pair_and_historical_local_replay(self):
        items,pins=pair(make(0),make(1))
        a=policy.check_two_locators(items,pins)
        self.assertEqual(a["status"],"PAIR_BOUND_MATCH")
        self.assertEqual(a,policy.check_two_locators(items,pins))
        self.assertTrue(a["common_projection_matched"])
        self.assertEqual([x["status"] for x in a["locator_results"]],["LOCATOR_BOUND_MATCH"]*2)
        self.authority_false(a)

    def test_individually_matching_re_pinned_conflict(self):
        items,pins=pair(make(0),make(1,polarity="affirm"))
        out=policy.check_two_locators(items,pins)
        self.refused(out,"COMMON_PROJECTION_DISAGREEMENT")
        self.assertEqual([x["status"] for x in out["locator_results"]],["LOCATOR_BOUND_MATCH"]*2)

    def test_individually_matching_route_conflict(self):
        items,pins=pair(make(0),make(1,decision="OTHER_REVIEW"))
        self.refused(policy.check_two_locators(items,pins),"COMMON_PROJECTION_DISAGREEMENT")

    def test_pair_preflight_order_and_wrong_pin(self):
        items,pins=pair(make(0),make(1))
        with patch.object(locator,"check_line_locator",side_effect=AssertionError("called too early")):
            for a,b in ((items[::-1],pins),(items,pins[::-1]),(items,((pins[0][0],pins[1][1]),(pins[1][0],pins[0][1])))):
                self.refused(policy.check_two_locators(a,b),"PAIR_PIN_MISMATCH")
            self.refused(policy.check_two_locators((items[0],items[0]),(pins[0],pins[0])),"PAIR_PINS_NOT_DISTINCT")

    def test_pair_shape_and_bounds(self):
        items,pins=pair(make(0),make(1))
        self.refused(policy.check_two_locators(items[:1],pins),"PAIR_SHAPE")
        self.refused(policy.check_two_locators(items,pins[:1]),"PAIR_PINS_INVALID")
        self.refused(policy.check_two_locators(items,(("X"*64,pins[0][1]),pins[1])),"PAIR_PINS_INVALID")
        for bad in ({**items[1],"extra":b"x"},{**items[1],"source_raw":b"x"*(locator.MAX_SOURCE_BYTES+1)}):
            self.refused(policy.check_two_locators((items[0],bad),pins),"PAIR_INPUT_SHAPE_OR_SIZE")

    def test_wrong_source_and_wrong_reply(self):
        items,pins=pair(make(0),make(1))
        for bad in ({**items[1],"source_raw":SOURCES[0]},{**items[1],"reply_raw":items[0]["reply_raw"]}):
            out=policy.check_two_locators((items[0],bad),pins)
            self.refused(out,"LOCATOR_REFUSE")
            self.assertEqual(out["locator_results"][0]["status"],"LOCATOR_BOUND_MATCH")
            self.assertEqual(out["locator_results"][1]["status"],"REFUSE")

    def test_same_source_bytes_different_url(self):
        items,pins=pair(make(0),make(1,source=SOURCES[0]))
        self.refused(policy.check_two_locators(items,pins),"SOURCES_NOT_DISTINCT")

    def test_same_url_different_bytes(self):
        items,pins=pair(make(0),make(1,url=URLS[0]))
        self.refused(policy.check_two_locators(items,pins),"SOURCES_NOT_DISTINCT")

if __name__=="__main__":
    unittest.main()
