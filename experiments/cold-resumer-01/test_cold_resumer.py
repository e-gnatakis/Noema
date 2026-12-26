"""Actual local fixture checks, not matched-agent benchmark cases."""
import copy
import os
import unittest

import experiment as x

HISTORICAL = [
    "3b259337b26b124d568920aab4ebab1b1e6368998f3d8a6615d0df8ca52fe665",
    "e6a4eb5c4954258c80757de923b62b2b3be444bca0430f396857a371ffe4bb8c",
]


class ColdResumerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = os.environ.get("NOEMA_COLD_RESUMER_SOURCE_DIR")
        if not cls.source:
            raise RuntimeError("NOEMA_COLD_RESUMER_SOURCE_DIR requires exact public ATG e2/e3")

    def both(self, guarded):
        native = x.run(self.source, x.NATIVE, guarded)
        positional = x.run(self.source, x.POSITIONAL, guarded)
        self.assertEqual(native, positional)
        self.assertEqual(native["historical_receipts"], HISTORICAL)
        for k in ("truth_verified", "authorization_established", "canonical_promotion_authorized"):
            self.assertIs(native[k], False)
        return native

    def test_guarded_equivalent_carriers(self):
        r = self.both(True)
        self.assertEqual([e["status"] for e in r["events"]], [
            "EVIDENCE_REFUSE", "OPEN_NONPROMOTING", "LOCAL_RECORDED", "LOCAL_RECORDED",
            "STALE_HEAD_REFUSE", "DUPLICATE_NOOP", "ID_REUSE_REFUSE", "UNKNOWN_HEAD",
        ])
        self.assertEqual([e["writes"] for e in r["events"]], [0,0,1,2,2,2,2,2])
        self.assertEqual(r["checker_calls"], 4)
        self.assertEqual(r["wrong_advances"], 0)
        self.assertEqual([e["request_id"] for e in r["history"]], ["A1","B1"])
        self.assertEqual(set(r["current"]), {"A-coarse","B-native"})
        for e in r["history"]:
            self.assertEqual(e["previous_actual"], e["expected_head"])
            self.assertEqual(r["current"][e["claim_key"]], e["next_head"])

    def test_historical_only_control_same_checker(self):
        r = self.both(False)
        self.assertEqual([e["status"] for e in r["events"]], [
            "EVIDENCE_REFUSE", "OPEN_NONPROMOTING", "LOCAL_RECORDED", "LOCAL_RECORDED",
            "LOCAL_RECORDED", "LOCAL_RECORDED", "REQUEST_MISMATCH", "UNKNOWN_HEAD",
        ])
        self.assertEqual([e["writes"] for e in r["events"]], [0,0,1,2,3,4,4,4])
        self.assertEqual(r["checker_calls"], 6)
        self.assertEqual(r["wrong_advances"], 2)
        self.assertEqual([e["request_id"] for e in r["history"]], ["A1","B1","A2","A1"])
        self.assertEqual([e["wrong_advance"] for e in r["history"]], [False,False,True,True])

    def test_cannot_rebase_stale_frozen_request_or_reuse_id_with_tampered_bytes(self):
        heads,frozen,schedule,_ = x.fixture(self.source)
        for carrier in (x.NATIVE,x.POSITIONAL):
            receiver = x.IsolatedReceiver(heads,frozen,True)
            _,ma,a,raw = schedule[2]
            ma_task = x.transport(ma["checker"],a,carrier)
            self.assertEqual(receiver.receive(ma,ma_task,raw),"LOCAL_RECORDED")
            snapshot = receiver.state
            _,ma2,a2,raw2 = schedule[4]
            rebased = {**ma2,"expected_head":snapshot[0]["A-coarse"]}
            self.assertEqual(receiver.receive(rebased,x.transport("premise",a2,carrier),raw2),
                             "REQUEST_MISMATCH")
            self.assertIs(receiver.state,snapshot)
            changed = dict(raw)
            changed["e3"] = raw["e3"][:-1] + bytes([raw["e3"][-1]^1])
            self.assertEqual(receiver.receive(ma,ma_task,changed),"ID_REUSE_REFUSE")
            self.assertIs(receiver.state,snapshot)
            self.assertEqual(receiver.receive(ma,ma_task,raw),"DUPLICATE_NOOP")
            self.assertIs(receiver.state,snapshot)
            self.assertEqual(receiver.check_calls,1)


if __name__ == "__main__":
    unittest.main()
