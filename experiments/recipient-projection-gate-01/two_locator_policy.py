"""Opt-in coherence for two distinct caller-selected line-locator envelopes."""
import projection_gate as gate
import line_locator_policy as locator

FORMAT = "NOEMA-TWO-LOCATOR-CHECK/0.1"
KEYS = {"reply_raw", "contract_raw", "locator_state_raw", "source_raw"}
LIMITS = {"reply_raw": gate.MAX_BYTES, "contract_raw": gate.MAX_BYTES,
          "locator_state_raw": locator.MAX_STATE_BYTES, "source_raw": locator.MAX_SOURCE_BYTES}


def check_two_locators(items, expected_pairs):
    """Two ordered (contract SHA256, locator-state SHA256) pins, independently chosen."""
    result = {"format": FORMAT, "status": "REFUSE", "reason": None,
              "pair_pins_matched": False, "distinct_sources_matched": False,
              "common_projection_matched": False, "locator_results": [],
              "authorization_established": False, "producer_authenticated": False,
              "source_identity_authenticated": False, "truth_verified": False}

    def refuse(reason):
        result["reason"] = reason
        return result

    if type(items) is not tuple or len(items) != 2:
        return refuse("PAIR_SHAPE")
    if (type(expected_pairs) is not tuple or len(expected_pairs) != 2
            or any(type(pair) is not tuple or len(pair) != 2
                   or any(type(pin) is not str or gate.SHA.fullmatch(pin) is None for pin in pair)
                   for pair in expected_pairs)):
        return refuse("PAIR_PINS_INVALID")
    if (expected_pairs[0][0] == expected_pairs[1][0]
            or expected_pairs[0][1] == expected_pairs[1][1]):
        return refuse("PAIR_PINS_NOT_DISTINCT")
    if any(type(item) is not dict or set(item) != KEYS
           or any(type(item[k]) is not bytes or not 0 < len(item[k]) <= LIMITS[k] for k in KEYS)
           for item in items):
        return refuse("PAIR_INPUT_SHAPE_OR_SIZE")
    # Freeze references to immutable raw bytes before calculating either check.
    items = tuple(dict(item) for item in items)
    if any((gate.sha(item["contract_raw"]), gate.sha(item["locator_state_raw"])) != pins
           for item, pins in zip(items, expected_pairs)):
        return refuse("PAIR_PIN_MISMATCH")
    result["pair_pins_matched"] = True
    for item, (contract_pin, state_pin) in zip(items, expected_pairs):
        result["locator_results"].append(locator.check_line_locator(
            item["reply_raw"], item["contract_raw"], contract_pin,
            locator_state_raw=item["locator_state_raw"],
            expected_locator_state_sha256=state_pin, source_raw=item["source_raw"]))
    if any(x["status"] != "LOCATOR_BOUND_MATCH" for x in result["locator_results"]):
        return refuse("LOCATOR_REFUSE")
    states = [gate.strict(item["locator_state_raw"]) for item in items]
    if (states[0]["source_url"] == states[1]["source_url"]
            or states[0]["source_sha256"] == states[1]["source_sha256"]):
        return refuse("SOURCES_NOT_DISTINCT")
    result["distinct_sources_matched"] = True
    # The individual checks already bound each exact reply projection to its
    # pinned contract. Compare everything except the distinct locator context.
    common = [{k: v for k, v in gate.strict(item["reply_raw"])["projection"].items()
               if k != "gate_context"} for item in items]
    if not gate.same(common[0], common[1]):
        return refuse("COMMON_PROJECTION_DISAGREEMENT")
    result["common_projection_matched"] = True
    result["status"] = "PAIR_BOUND_MATCH"
    return result
