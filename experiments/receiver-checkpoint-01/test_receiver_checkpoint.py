"""Actual local receiver-state recovery controls using pinned public evidence."""
import copy
import os
import unittest

import receiver_checkpoint as cp

x = cp.cold


class ReceiverCheckpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = os.environ.get("NOEMA_RECEIVER_CHECKPOINT_SOURCE_DIR")
        if not cls.source:
            raise RuntimeError("NOEMA_RECEIVER_CHECKPOINT_SOURCE_DIR requires exact public ATG e2/e3")

    def setUp(self):
        self.heads,self.frozen,self.schedule,_ = x.fixture(self.source)
        self.receiver = x.IsolatedReceiver(self.heads,self.frozen,True)
        self.ma,self.a,self.ra = self.schedule[2][1:]
        self.mb,self.b,self.rb = self.schedule[3][1:]
        self.ma2,self.a2,self.ra2 = self.schedule[4][1:]
        self.assertEqual(self.receiver.receive(self.ma,x.transport("premise",self.a,x.NATIVE),self.ra),
                         "LOCAL_RECORDED")
        self.old = cp.export_checkpoint(self.receiver,self.heads)
        self.assertEqual(self.receiver.receive(self.mb,x.transport("literal",self.b,x.POSITIONAL),self.rb),
                         "LOCAL_RECORDED")
        self.current = cp.export_checkpoint(self.receiver,self.heads)
        self.current_pin = cp.digest(self.current)
        self.assertNotEqual(cp.digest(self.old),self.current_pin)

    def rejected(self, raw, expected, code, initial=None, frozen=None):
        with self.assertRaisesRegex(cp.CheckpointError,"^"+code+"$"):
            cp.restore_checkpoint(raw,expected,self.heads if initial is None else initial,
                                  self.frozen if frozen is None else frozen)

    def test_existing_in_memory_receiver_needs_restored_authoritative_state(self):
        # Both resets below are deliberate isolated controls, not production
        # faults or new source/theorem results.
        stale = x.IsolatedReceiver(self.heads,self.frozen,True)
        duplicate = x.IsolatedReceiver(self.heads,self.frozen,True)
        self.assertEqual(stale.receive(self.ma2,self.a2,self.ra2),"LOCAL_RECORDED")
        self.assertEqual(duplicate.receive(self.ma,self.a,self.ra),"LOCAL_RECORDED")
        self.assertNotEqual(stale.state[0]["A-coarse"],self.receiver.state[0]["A-coarse"])
        self.assertEqual(self.receiver.receive(self.ma2,self.a2,self.ra2),"STALE_HEAD_REFUSE")
        self.assertEqual(self.receiver.receive(self.ma,self.a,self.ra),"DUPLICATE_NOOP")
        self.assertEqual(len(self.receiver.state[1]),2)

    def test_exact_restore_preserves_history_and_retry_semantics(self):
        r = cp.restore_checkpoint(self.current,self.current_pin,self.heads,self.frozen)
        self.assertEqual(r.state,self.receiver.state)
        self.assertEqual(cp.export_checkpoint(r,self.heads),self.current)
        snapshot = r.state
        self.assertEqual(r.receive(self.ma2,x.transport("premise",self.a2,x.POSITIONAL),self.ra2),
                         "STALE_HEAD_REFUSE")
        self.assertEqual(r.receive(self.ma,x.transport("premise",self.a,x.NATIVE),self.ra),
                         "DUPLICATE_NOOP")
        self.assertEqual(r.receive(self.mb,x.transport("literal",self.b,x.NATIVE),self.rb),
                         "DUPLICATE_NOOP")
        wrong = dict(self.ra)
        wrong["e3"] = self.ra["e3"][:-1] + bytes([self.ra["e3"][-1]^1])
        self.assertEqual(r.receive(self.ma,self.a,wrong),"ID_REUSE_REFUSE")
        _,mu,u,ru = self.schedule[-1]
        self.assertEqual(r.receive(mu,u,ru),"UNKNOWN_HEAD")
        self.assertIs(r.state,snapshot)
        self.assertEqual(r.check_calls,0)

    def test_current_pin_required_and_stale_or_mutated_snapshot_refused(self):
        self.rejected(self.current,None,"UNKNOWN_CURRENT_PIN")
        self.rejected(self.old,self.current_pin,"CHECKPOINT_PIN_MISMATCH")
        changed = self.current[:-1] + bytes([self.current[-1]^1])
        self.rejected(changed,self.current_pin,"CHECKPOINT_PIN_MISMATCH")
        # A caller that explicitly trusts an old digest can restore history.
        # This is NOT a currentness oracle or anti-rollback trust service.
        historical = cp.restore_checkpoint(self.old,cp.digest(self.old),self.heads,self.frozen)
        self.assertEqual(len(historical.state[1]),1)
        self.assertNotEqual(historical.state,self.receiver.state)
        extra = self.current+b"\n"
        self.rejected(extra,cp.digest(extra),"CHECKPOINT_CANONICAL_MISMATCH")

    def test_structure_and_external_context_even_with_separate_test_pin(self):
        body = x.g.strict_load(self.current)
        partial = copy.deepcopy(body)
        partial["history"].pop()
        raw = cp.canonical(partial)
        self.rejected(raw,cp.digest(raw),"CURRENT_HEAD_MISMATCH")
        forged = copy.deepcopy(body)
        forged["history"][0]["next_head"] = "0"*64
        raw = cp.canonical(forged)
        self.rejected(raw,cp.digest(raw),"HISTORY_CHAIN_MISMATCH")
        repeated = copy.deepcopy(body)
        repeated["history"].append(copy.deepcopy(repeated["history"][0]))
        raw = cp.canonical(repeated)
        self.rejected(raw,cp.digest(raw),"HISTORY_REQUEST_REUSED")
        wrong_heads = dict(self.heads)
        wrong_heads["A-coarse"] = "0"*64
        self.rejected(self.current,self.current_pin,"INITIAL_HEADS_MISMATCH",initial=wrong_heads)
        wrong_frozen = copy.deepcopy(self.frozen)
        wrong_frozen["A1"]["task_sha256"] = "0"*64
        self.rejected(self.current,self.current_pin,"FROZEN_REQUESTS_MISMATCH",frozen=wrong_frozen)

    def test_export_refuses_unguarded_or_partial_journal(self):
        with self.assertRaisesRegex(cp.CheckpointError,"^UNGUARDED_RECEIVER$"):
            cp.export_checkpoint(x.IsolatedReceiver(self.heads,self.frozen,False),self.heads)
        with self.receiver.lock:
            current,history,journal = self.receiver.state
            self.receiver.state = (current,history,{k:v for k,v in journal.items() if k != "A1"})
        with self.assertRaisesRegex(cp.CheckpointError,"^JOURNAL_MISMATCH$"):
            cp.export_checkpoint(self.receiver,self.heads)


if __name__ == "__main__":
    unittest.main()
