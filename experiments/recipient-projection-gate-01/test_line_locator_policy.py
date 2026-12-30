"""Synthetic source text only; no external source fetch or scientific inference."""
import copy
import hashlib
import json
import unittest
from unittest.mock import patch

import bound_receipt as receipt
import projection_gate as gate
from line_locator_policy import (check_line_locator, git_blob_sha1, STATE_PROFILE,
                                 RESULT_PROFILE, MAX_SOURCE_BYTES, MAX_STATE_BYTES)

SOURCE = "Synthetic heading\nA label for later review.\nNo actual experiment was performed.\n".encode()
URL = "https://example.org/report.txt"
FLAGS = ("authorization_established", "producer_authenticated",
         "source_identity_authenticated", "truth_verified")


def enc(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def state_for(raw=SOURCE, start=2, end=2, excerpt=b"A label for later review.\n", **changes):
    # Independent hash calculation, not the policy helper.
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw,
                        usedforsecurity=False).hexdigest()
    return dict({"profile": STATE_PROFILE, "claim_id": "c1", "source_url": URL,
                 "source_blob_sha1": blob, "source_sha256": hashlib.sha256(raw).hexdigest(),
                 "line_start": start, "line_end": end,
                 "excerpt_sha256": hashlib.sha256(excerpt).hexdigest()}, **changes)


def projection(state):
    return {"decision": "REVIEW_SOURCE_LABEL", "merge_authorized": False,
            "scientific_truth_established": False, "pins": {"sample": "synthetic"},
            "claims": [{"id": "c1", "actor": "synthetic-author", "mode": "reported",
                        "certainty": "certain", "scope": {"dimension": "sample", "target": "draft"},
                        "predicate": "experiment-executed", "subject": "synthetic-result",
                        "polarity": "affirm", "evidence": [URL]}],
            "gate_context": {"evidence_locator": {k: v for k, v in state.items() if k != "profile"}}}


def fixture(state=None, p=None, task="locator-example"):
    state = state_for() if state is None else state
    p = projection(state) if p is None else p
    contract = enc({"profile": gate.PROFILE, "task_id": task, "expected_projection": p})
    pin = gate.sha(contract)
    reply = enc({"request": {"task_id": task, "contract_sha256": pin}, "projection": p})
    locator_raw = enc(state)
    return reply, contract, pin, locator_raw, gate.sha(locator_raw)


def run(case, *, source=SOURCE, reply=None, contract=None, contract_pin=None,
        state_raw=None, state_pin=None):
    r, c, cp, s, sp = case
    return check_line_locator(r if reply is None else reply, c if contract is None else contract,
                              cp if contract_pin is None else contract_pin,
                              locator_state_raw=s if state_raw is None else state_raw,
                              expected_locator_state_sha256=sp if state_pin is None else state_pin,
                              source_raw=source)


class LineLocatorTests(unittest.TestCase):
    def assert_flags(self, out):
        self.assertTrue(all(out[k] is False for k in FLAGS))
        self.assertEqual(out["format"], RESULT_PROFILE)

    def refuse(self, out, reason, *, generic_match=True):
        self.assertEqual(out["status"], "REFUSE")
        self.assertEqual(out["reason"], reason)
        self.assert_flags(out)
        self.assertEqual(out["gate_result"]["status"], "BOUND_MATCH" if generic_match else "REFUSE")
        self.assertFalse(out["excerpt_pin_matched"])

    def match(self, case, source=SOURCE):
        out = run(case, source=source)
        self.assertEqual(out["status"], "LOCATOR_BOUND_MATCH")
        self.assertIsNone(out["reason"])
        self.assert_flags(out)
        self.assertTrue(all(out[k] is True for k in ("locator_state_pin_matched",
                            "source_pin_matched", "excerpt_pin_matched", "claim_evidence_link_matched")))
        self.assertEqual(out["contract_sha256"], case[2])
        self.assertEqual(out["locator_state_sha256"], case[4])
        self.assertEqual(out["source_sha256"], gate.sha(source))
        self.assertEqual(out["reply_sha256"], gate.sha(case[0]))
        self.assertEqual(out["excerpt_sha256"], json.loads(case[3])["excerpt_sha256"])
        self.assertEqual(out, run(case, source=source))
        return out

    def test_synthetic_locator_does_not_infer_support(self):
        # The source expressly says no experiment ran, yet this only binds
        # the caller's excerpt to a reported (inconsistent) claim's URL.
        case = fixture()
        self.match(case)
        self.assertEqual(git_blob_sha1(SOURCE), state_for()["source_blob_sha1"])
        self.assertEqual(gate.check(*case[:3])["status"], "BOUND_MATCH")
        archive = receipt.make_receipt(*case[:3])
        self.assertIsNotNone(archive)
        self.assertEqual(receipt.verify_receipt(archive, *case[:3]), archive)

    def test_lf_crlf_and_unterminated_final_line(self):
        for raw, start, end, excerpt in (
            (b"A\r\nB\r\nC", 1, 2, b"A\r\nB\r\n"),
            (b"A\r\nB\r\nC", 3, 3, b"C"),
            ("α\nβ\n".encode(), 2, 2, "β\n".encode()),
            (b"A\n\n", 2, 2, b"\n"),
            (b"A\rB", 1, 1, b"A\rB"),
            (b"A", 1, 1, b"A"),
            (b"A\n" * 100, 1, 100, b"A\n" * 100),
        ):
            with self.subTest(raw=raw, start=start, end=end):
                self.match(fixture(state_for(raw, start, end, excerpt)), raw)

    def test_generic_refusal_precedes_extra_check(self):
        case = fixture()
        self.refuse(run(case, reply=b"{}"), "GENERIC_GATE_REFUSE", generic_match=False)
        self.refuse(run(case, contract_pin="0" * 64), "GENERIC_GATE_REFUSE", generic_match=False)
        self.refuse(run(case, reply=enc(projection(state_for()))), "GENERIC_GATE_REFUSE", generic_match=False)
        authority = projection(state_for())
        authority["merge_authorized"] = True
        self.refuse(run(fixture(p=authority)), "GENERIC_GATE_REFUSE", generic_match=False)
        self.assertIsNone(run(case, reply=b"{}")["locator_state_sha256"])

    def test_independent_locator_pin_preflight(self):
        case = fixture()
        for pin in ("F"*64, "short", False):
            self.refuse(run(case, state_pin=pin), "INVALID_EXPECTED_LOCATOR_STATE_PIN")
        for raw in (b"", b"x"*(MAX_STATE_BYTES+1), "not-bytes"):
            self.refuse(run(case, state_raw=raw), "LOCATOR_STATE_SIZE")
        # A separate state replacement cannot silently choose its own pin.
        new = enc(state_for(start=1, end=1, excerpt=b"Synthetic heading\n"))
        self.refuse(run(case, state_raw=new), "LOCATOR_STATE_PIN_MISMATCH")
        unrelated = fixture(state_for(start=1, end=1, excerpt=b"Synthetic heading\n"))
        self.refuse(run(unrelated, state_raw=new, state_pin=case[4]), "LOCATOR_STATE_PIN_MISMATCH")
        padded = case[3] + b" " * (MAX_STATE_BYTES - len(case[3]))
        self.match((*case[:3], padded, gate.sha(padded)))

    def test_malformed_state_json_and_shape(self):
        case = fixture()
        for raw in (b"{", b'{"a":1,"a":2}', b'{"a":1.0}', b'{"a":NaN}', b"\xff"):
            self.refuse(run(case, state_raw=raw, state_pin=gate.sha(raw)), "INVALID_LOCATOR_STATE_JSON")
        states = [state_for(line_start=True), state_for(line_end=False),
                  state_for(source_blob_sha1="x"*40), state_for(source_sha256="X"*64),
                  state_for(excerpt_sha256="x"*64), state_for(claim_id=[]),
                  state_for(source_url=URL+"#L2"), state_for(source_url=URL+"?x=1"),
                  state_for(profile="other"), state_for(extra=False), {}, []]
        missing = state_for();del missing["source_url"];states.append(missing)
        for state in states:
            raw = enc(state)
            with self.subTest(state=state):
                self.refuse(run(case, state_raw=raw, state_pin=gate.sha(raw)), "INVALID_LOCATOR_STATE_FIELDS")

    def test_repin_generic_context_adverse_cases(self):
        # The generic gate and its archive still match these caller-selected
        # opaque contexts. The additional policy must refuse each one.
        independently_selected = fixture()
        changes = ({"line_start": True}, {"line_start": 1, "line_end": 1,
                                             "excerpt_sha256": gate.sha(b"Synthetic heading\n")},
                   {"claim_id": "c2"}, {"source_url": "https://example.org/other.txt"},
                   {"source_blob_sha1": "0"*40}, {"source_sha256": "0"*64},
                   {"excerpt_sha256": "0"*64})
        for change in changes:
            p = projection(state_for())
            p["gate_context"]["evidence_locator"].update(change)
            new = fixture(p=p)
            self.assertEqual(gate.check(*new[:3])["status"], "BOUND_MATCH")
            old = receipt.make_receipt(*new[:3])
            self.assertIsNotNone(old)
            self.assertEqual(receipt.verify_receipt(old, *new[:3]), old)
            self.refuse(run(new, state_raw=independently_selected[3],
                            state_pin=independently_selected[4]), "LOCATOR_STATE_CONTRACT_MISMATCH")

    def test_context_closed_shape_and_claim_evidence_link(self):
        for context in ({}, {"evidence_locator": []}, {"evidence_locator": {}},
                        {**projection(state_for())["gate_context"], "extra": False}):
            p = projection(state_for());p["gate_context"] = context
            self.refuse(run(fixture(p=p)), "LOCATOR_CONTEXT_SHAPE")
        p = projection(state_for());del p["gate_context"]
        self.refuse(run(fixture(p=p)), "LOCATOR_CONTEXT_SHAPE")
        p = projection(state_for());p["claims"][0]["evidence"] = ["https://example.org/other.txt"]
        self.refuse(run(fixture(p=p)), "CLAIM_EVIDENCE_BINDING")
        missing = state_for(claim_id="c2")
        self.refuse(run(fixture(missing)), "CLAIM_EVIDENCE_BINDING")

    def test_source_pins_size_and_encoding(self):
        case = fixture()
        for raw in (b"", b"x"*(MAX_SOURCE_BYTES+1), bytearray(SOURCE), "bad"):
            self.refuse(run(case, source=raw), "SOURCE_SIZE")
        self.refuse(run(case, source=SOURCE+b"\n"), "SOURCE_PIN_MISMATCH")
        for changes in ({"source_blob_sha1": "0"*40}, {"source_sha256": "0"*64}):
            self.refuse(run(fixture(state_for(**changes))), "SOURCE_PIN_MISMATCH")
        largest = b"A" * MAX_SOURCE_BYTES
        self.match(fixture(state_for(largest, 1, 1, largest)), largest)
        bad = b"A\n\xff\n"
        self.refuse(run(fixture(state_for(bad, 2, 2, b"\xff\n")),source=bad), "SOURCE_NOT_UTF8")

    def test_range_and_excerpt_pin_adverse_cases(self):
        for start,end in ((0,1), (2,1), (-1,1), (1,4), (1,101), (1,MAX_SOURCE_BYTES+1)):
            self.refuse(run(fixture(state_for(start=start,end=end))), "LINE_RANGE")
        # An independently repinned but erroneous excerpt cannot pass when
        # the source bytes and exact declared range disagree with its hash.
        self.refuse(run(fixture(state_for(excerpt_sha256="0"*64))), "EXCERPT_DIGEST_MISMATCH")
        self.refuse(run(fixture(state_for(excerpt=b"A label for later review."))), "EXCERPT_DIGEST_MISMATCH")
        # A terminal LF does not create an extra line.
        raw = b"A\n"
        self.refuse(run(fixture(state_for(raw,2,2,b"")), source=raw), "LINE_RANGE")

    def test_direct_fragment_grammar_still_refused_no_fallback(self):
        for suffix in ("#L2", "#L2-L2", "?plain=1"):
            p = projection(state_for());p["claims"][0]["evidence"] = [URL+suffix]
            result = run(fixture(p=p))
            self.refuse(result, "GENERIC_GATE_REFUSE", generic_match=False)
            self.assertEqual(result["gate_result"]["reason"], "INVALID_TRUSTED_CONTRACT")

    def test_rechecked_generic_receipt_never_upgrades(self):
        case = fixture()
        stored = receipt.make_receipt(*case[:3])
        out = self.match(case)
        self.assertEqual(stored, receipt.make_receipt(*case[:3]))
        self.assertNotIn(b"locator_state_sha256", stored)
        self.assertNotEqual(enc(out), stored)
        old = fixture(task="old-task")
        self.refuse(run(case, reply=old[0]), "GENERIC_GATE_REFUSE", generic_match=False)

    def test_no_path_or_network_reads_from_locator(self):
        case = fixture()
        # The gate and all modules are imported before patching; this checks
        # the actual API invocation, not the normal Python import machinery.
        with patch("builtins.open", side_effect=AssertionError("unexpected file access")), \
             patch("pathlib.Path.open", side_effect=AssertionError("unexpected path access")), \
             patch("os.open", side_effect=AssertionError("unexpected descriptor access")), \
             patch("socket.socket", side_effect=AssertionError("unexpected network access")):
            self.match(case)


if __name__ == "__main__":
    unittest.main()
