import hashlib
import json
import unittest
from unittest.mock import patch

import projection_gate as gate
import bound_receipt as receipt
from ci_routing_policy import check_ci_route, STATE_PROFILE, RESULT_PROFILE

FAILED = {"profile": STATE_PROFILE, "repo": "e-gnatakis/LibraryOfAlexandriAI",
          "pr": 126, "head": "2a1e2ac32ce1a635356a80f193c8c887e22ba1ec",
          "run_id": 52697171677, "run_status": "completed", "run_conclusion": "failure"}
SUCCESS = dict(FAILED, head="3cec15b7acde6b17851581a2c127b6c4678ca031",
               run_id=52698140268, run_conclusion="success")
HOLD = "HOLD_CURRENT_HEAD_GATE"
READY = "READY_FOR_REVIEW"
WAIT = "WAIT_FOR_CURRENT_HEAD_CI"


def enc(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fixture(state, decision, task="ci-review-1", *, pins=None, context=None, authority=False):
    report = "completed" if state["run_status"] != "completed" else "passed"
    polarity = "affirm" if state["run_conclusion"] == "success" else "deny"
    p = {"decision": decision, "merge_authorized": authority,
         "scientific_truth_established": False,
         "pins": {k: v for k, v in state.items() if k != "profile"} if pins is None else pins,
         "claims": [{"id": "c1", "actor": "github-actions", "mode": "reported",
          "certainty": "certain", "scope": {"dimension": "ci-run", "target": f'run-{state["run_id"]}'},
          "predicate": report, "subject": "validate-registry", "polarity": polarity,
          "evidence": [f'https://github.com/{state["repo"]}/actions/runs/{state["run_id"]}']}]}
    if context is not None:
        p["gate_context"] = context
    contract = enc({"profile": gate.PROFILE, "task_id": task, "expected_projection": p})
    pin = sha(contract)
    reply = enc({"request": {"task_id": task, "contract_sha256": pin}, "projection": p})
    raw_state = enc(state)
    return reply, contract, pin, raw_state, sha(raw_state)


def run(case, *, reply=None, contract=None, contract_pin=None, state=None, state_pin=None):
    r, c, cp, s, sp = case
    return check_ci_route(r if reply is None else reply, c if contract is None else contract,
                          cp if contract_pin is None else contract_pin,
                          ci_state_raw=s if state is None else state,
                          expected_ci_state_sha256=sp if state_pin is None else state_pin)


class CIRoutingTests(unittest.TestCase):
    def refused(self, result, reason):
        self.assertEqual(result["status"], "REFUSE")
        self.assertEqual(result["reason"], reason)
        self.assert_authority_false(result)

    def assert_authority_false(self, result):
        self.assertTrue(all(result[k] is False for k in
                            ("authorization_established", "producer_authenticated", "truth_verified")))

    def matched(self, case, decision):
        out = run(case)
        self.assertEqual(out["format"], RESULT_PROFILE)
        self.assertEqual(out["status"], "POLICY_BOUND_MATCH")
        self.assertIsNone(out["reason"])
        self.assertIs(out["ci_state_pin_matched"], True)
        self.assertEqual(out["derived_decision"], decision)
        self.assertEqual(out["ci_state_sha256"], case[4])
        self.assertEqual(out["contract_sha256"], case[2])
        self.assertEqual(out["reply_sha256"], sha(case[0]))
        self.assertEqual(out["gate_result"]["status"], "BOUND_MATCH")
        self.assert_authority_false(out)

    def test_actual_reported_failure_and_success_and_wrong_caller(self):
        for state, good, wrong in ((FAILED, HOLD, READY), (SUCCESS, READY, HOLD)):
            with self.subTest(run=state["run_id"]):
                self.matched(fixture(state, good), good)
                case = fixture(state, wrong, "wrong-caller-route")
                # The generic gate intentionally trusts the independently pinned decision.
                self.assertEqual(gate.check(*case[:3])["status"], "BOUND_MATCH")
                old_receipt = receipt.make_receipt(*case[:3])
                self.assertIsNotNone(old_receipt)
                self.assertEqual(receipt.verify_receipt(old_receipt, *case[:3]), old_receipt)
                result = run(case)
                self.refused(result, "CALLER_ROUTE_COHERENCE")
                self.assertEqual(result["gate_result"]["status"], "BOUND_MATCH")
                self.assertEqual(result["derived_decision"], good)

    def test_bounded_status_pair_matrix(self):
        base = fixture(FAILED, HOLD)
        for status in ("queued", "in_progress", "completed", "waiting", None):
            for conclusion in (None, "failure", "success", "cancelled", True):
                state = dict(FAILED, run_status=status, run_conclusion=conclusion)
                with self.subTest(status=status, conclusion=conclusion):
                    if status in ("queued", "in_progress") and conclusion is None:
                        self.matched(fixture(state, WAIT), WAIT)
                        self.refused(run(fixture(state, READY)), "CALLER_ROUTE_COHERENCE")
                    elif status == "completed" and conclusion in ("failure", "success"):
                        decision = HOLD if conclusion == "failure" else READY
                        self.matched(fixture(state, decision), decision)
                    else:
                        raw = enc(state)
                        result = run(base, state=raw, state_pin=sha(raw))
                        self.refused(result, "UNSUPPORTED_CI_STATUS_PAIR")
                        self.assertIsNone(result["gate_result"])

    def test_state_pin_preflight_and_malformed_json(self):
        case = fixture(FAILED, HOLD)
        self.refused(run(case, state_pin="F" * 64), "INVALID_EXPECTED_CI_STATE_PIN")
        with patch.object(gate, "strict", side_effect=AssertionError("parsed before state pin")):
            self.refused(run(case, state_pin="0" * 64), "CI_STATE_PIN_MISMATCH")
        for raw in (b"", b"x" * 4097, "not-bytes"):
            self.refused(run(case, state=raw), "CI_STATE_SIZE")
        for raw in (b'{', b'{"profile":1,"profile":2}', b'\xff', b'{"x":1.0}', b'{"x":NaN}'):
            with self.subTest(raw=raw):
                self.refused(run(case, state=raw, state_pin=sha(raw)), "INVALID_CI_STATE_JSON")

    def test_invalid_state_fields(self):
        case = fixture(FAILED, HOLD)
        variants = [dict(FAILED, pr=True), dict(FAILED, pr=-1), dict(FAILED, run_id=0),
                    dict(FAILED, run_id="52697171677"), dict(FAILED, run_id=2 ** 53),
                    dict(FAILED, profile="other"), dict(FAILED, head="A" * 40),
                    dict(FAILED, head="0" * 39), dict(FAILED, repo="missing-owner"),
                    dict(FAILED, run_attempt=1), {}, []]
        missing = dict(FAILED)
        del missing["run_conclusion"]
        variants.append(missing)
        for state in variants:
            raw = enc(state)
            with self.subTest(state=state):
                result = run(case, state=raw, state_pin=sha(raw))
                self.refused(result, "INVALID_CI_STATE_FIELDS")
                self.assertIsNone(result["gate_result"])

    def test_current_state_refuses_historical_input_and_reply(self):
        old = fixture(FAILED, HOLD, "old-ci-run")
        new = fixture(SUCCESS, READY, "new-ci-run")
        self.matched(old, HOLD)
        self.matched(new, READY)
        self.refused(run(new, state=old[3]), "CI_STATE_PIN_MISMATCH")
        result = run(old, state=new[3], state_pin=new[4])
        self.refused(result, "CI_TUPLE_CONTRACT_MISMATCH")
        self.assertEqual(result["gate_result"]["status"], "BOUND_MATCH")
        result = run(new, reply=old[0])
        self.refused(result, "GENERIC_GATE_REFUSE")
        self.assertEqual(result["gate_result"]["reason"], "REQUEST_BINDING_MISMATCH")
        self.refused(run(new, contract=old[1]), "GENERIC_GATE_REFUSE")

    def test_same_decision_different_exact_run_tuple(self):
        original = fixture(FAILED, HOLD)
        for state in (dict(FAILED, repo="example/other"), dict(FAILED, pr=127),
                      dict(FAILED, head="0" * 40), dict(FAILED, run_id=52697171678)):
            raw = enc(state)
            with self.subTest(state=state):
                result = run(original, state=raw, state_pin=sha(raw))
                self.refused(result, "CI_TUPLE_CONTRACT_MISMATCH")
                self.assertEqual(result["gate_result"]["status"], "BOUND_MATCH")
        queued = dict(FAILED, run_status="queued", run_conclusion=None)
        running = dict(queued, run_status="in_progress")
        old_wait = fixture(queued, WAIT)
        raw = enc(running)
        self.refused(run(old_wait, state=raw, state_pin=sha(raw)), "CI_TUPLE_CONTRACT_MISMATCH")

    def test_wrong_recipient_decision_and_legacy_bare_reply(self):
        case = fixture(FAILED, HOLD)
        changed = json.loads(case[0])
        changed["projection"]["decision"] = READY
        result = run(case, reply=enc(changed))
        self.refused(result, "GENERIC_GATE_REFUSE")
        self.assertEqual(result["gate_result"]["reason"], "EXACT_PROJECTION_MISMATCH")
        self.refused(run(case, reply=enc(changed["projection"])), "GENERIC_GATE_REFUSE")

    def test_closed_route_pins_context_and_authority(self):
        pins = {k: v for k, v in FAILED.items() if k != "profile"}
        missing = dict(pins)
        del missing["repo"]
        for bad in (missing, dict(pins, job_id=163087652562), dict(pins, pr=True)):
            self.refused(run(fixture(FAILED, HOLD, pins=bad)), "CI_TUPLE_CONTRACT_MISMATCH")
        self.refused(run(fixture(FAILED, HOLD, context={})), "CI_CONTEXT_UNSUPPORTED")
        self.refused(run(fixture(FAILED, HOLD, authority=True)), "GENERIC_GATE_REFUSE")
        self.refused(run(fixture(FAILED, HOLD, pins=dict(pins, merge_authorized=True))),
                     "GENERIC_GATE_REFUSE")


if __name__ == "__main__":
    unittest.main()
