"""Dependency-free validators for normalized B11 candidate A-C fixtures."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
REQUIRED = {"alt_disputed_status", "alt_other_run_coverage", "alt_current_claim_scope", "alt_measurement_target"}

class CandidateValidationError(ValueError):
    pass

def req(ok, message):
    if not ok:
        raise CandidateValidationError(message)

def uniq(values, label):
    req(all(isinstance(x, str) and x for x in values), f"{label}: empty identifier")
    req(len(values) == len(set(values)), f"{label}: duplicate identifier")
    return set(values)

def common(doc, candidate, schema):
    req(doc.get("candidate") == candidate and doc.get("schema_version") == schema and doc.get("case_id") == "B11", f"{candidate}: invalid envelope")
    ps, ts = doc.get("participants"), doc.get("turns")
    req(isinstance(ps, list) and isinstance(ts, list), f"{candidate}: invalid arrays")
    pids, tids = uniq([x.get("id") for x in ps], "participants"), uniq([x.get("id") for x in ts], "turns")
    req(pids == {"A", "B", "C"} and tids == {f"t{i}" for i in range(1, 9)}, f"{candidate}: participant/turn mismatch")
    for i, t in enumerate(ts, 1):
        req(t.get("id") == f"t{i}" and t.get("sequence") == i and t.get("speaker_id") in pids, f"{candidate}: invalid turn order/speaker")
    return pids, tids

def validate_a(doc):
    pids, tids = common(doc, "A", "noema.b11.graph/0.1")
    nodes, edges, alts = doc.get("nodes"), doc.get("edges"), doc.get("alternatives")
    req(all(isinstance(x, list) for x in (nodes, edges, alts)), "A: invalid arrays")
    nids = uniq([x.get("id") for x in nodes], "A nodes")
    req(all(isinstance(n.get("kind"), str) and n["kind"] for n in nodes), "A: node kind required")
    for n in nodes:
        req(n.get("turn_id") is None or n["turn_id"] in tids, "A: invalid node turn")
        req(n.get("speaker_id") is None or n["speaker_id"] in pids, "A: invalid node speaker")
    endpoints = nids | pids | tids
    uniq([e.get("id") for e in edges], "A edges")
    relations = {"reports","attributed_to","does_not_endorse","does_not_verify","scoped_to","corrects","replaces_for_current_use","narrows_scope_to","removes_causal_commitment","leaves_causality_unknown","accepts","preserves_as_open","qualifies","supported_by","retains_historically","marks_superseded","current_replacement","attributes_status","pending_on","refers_to_current","excludes_from_current_reference","magnitude_unresolved"}
    for e in edges:
        req(e.get("source_id") in endpoints and e.get("target_id") in endpoints, "A: undeclared edge endpoint")
        req(e.get("relation") in relations and e.get("asserted_at_turn") in tids, "A: invalid relation/turn")
    kinds = {n["id"]: n["kind"] for n in nodes}
    kinds.update({p: "participant" for p in pids})
    kinds.update({t: "turn" for t in tids})
    endpoint_rules = {
        "reports": ({"report"}, {"proposition", "discourse_reference"}),
        "attributed_to": ({"report"}, {"participant"}),
        "does_not_endorse": ({"report"}, {"proposition", "observation", "discourse_reference"}),
        "does_not_verify": ({"report"}, {"evidence_source"}),
        "scoped_to": ({"observation"}, {"test_run"}),
        "corrects": ({"correction_event"}, {"proposition"}),
        "replaces_for_current_use": ({"correction_event"}, {"observation"}),
        "narrows_scope_to": ({"correction_event"}, {"test_run"}),
        "removes_causal_commitment": ({"correction_event"}, {"proposition"}),
        "leaves_causality_unknown": ({"observation"}, {"causal_question"}),
        "accepts": ({"acceptance_event"}, {"correction_event"}),
        "preserves_as_open": ({"acceptance_event"}, {"causal_question"}),
        "qualifies": ({"qualification"}, {"observation"}),
        "supported_by": ({"qualification"}, {"evidence_source"}),
        "retains_historically": ({"discourse_update"}, {"proposition"}),
        "marks_superseded": ({"discourse_update"}, {"proposition"}),
        "current_replacement": ({"discourse_update"}, {"observation"}),
        "attributes_status": ({"epistemic_status_attribution"}, {"observation"}),
        "pending_on": ({"epistemic_status_attribution"}, {"evidence_source"}),
        "refers_to_current": ({"report"}, {"discourse_reference"}),
        "excludes_from_current_reference": ({"report"}, {"proposition"}),
        "magnitude_unresolved": ({"qualification"}, {"observation"}),
    }
    for e in edges:
        source_kind, target_kind = kinds[e["source_id"]], kinds[e["target_id"]]
        allowed = endpoint_rules[e["relation"]]
        req(source_kind in allowed[0] and target_kind in allowed[1],
            f"A: incompatible endpoint kinds for {e['relation']}")
    aid = uniq([x.get("id") for x in alts], "A alternatives")
    req(aid == REQUIRED, "A: four alternatives must appear exactly once")
    node_kinds = {n["id"]: n["kind"] for n in nodes}
    expected_alt_kinds = {
        "alt_disputed_status": "epistemic_status_attribution",
        "alt_other_run_coverage": "observation",
        "alt_current_claim_scope": "discourse_reference",
        "alt_measurement_target": "measurement_target",
    }
    for a in alts:
        req(a.get("target_id") in nids and isinstance(a.get("readings"), list) and len(a["readings"]) >= 2,
            "A: invalid alternative target/readings")
        req(a.get("introduced_at_turn") in tids and isinstance(a.get("question"), str) and a["question"],
            "A: alternative needs a declared turn and question")
        req(node_kinds[a["target_id"]] == expected_alt_kinds[a["id"]],
            f"A: {a['id']} targets the wrong semantic node kind")
    req({"claim_1","claim_2","question_1","claim_3","status_1","current_claim_ref_1"} <= nids, "A: required nodes missing")
    claim2 = next(n for n in nodes if n["id"] == "claim_2")
    claim3 = next(n for n in nodes if n["id"] == "claim_3")
    req(claim2.get("attributes", {}).get("assertion_basis") == "participant_assertion_only" and
        claim2.get("attributes", {}).get("independent_verification") == "not_established",
        "A: participant assertion must remain distinct from independent verification")
    req(claim3.get("attributes", {}).get("consequence") == "magnitude_unresolved" and
        any(e["relation"] == "magnitude_unresolved" and e["source_id"] == "claim_3" for e in edges),
        "A: Turn 6 magnitude qualification missing")
    req(any(e["relation"] == "does_not_verify" for e in edges), "A: evidence boundary missing")
    req(any(e["relation"] == "does_not_endorse" and e["source_id"] == "report_2" and
            e["target_id"] == "current_claim_ref_1" for e in edges),
        "A: final report non-endorsement missing")

def validate_b(doc):
    pids, tids = common(doc, "B", "noema.b11.drs/0.1")
    updates = doc.get("updates")
    req(isinstance(updates, list) and len(updates) == 8, "B: exactly eight updates required")
    seen_refs, seen_conditions, seen_alts = set(), set(), set()
    signatures = {
        "asserts": (("participant",), ("proposition",)),
        "causal_claim": (("policy",), ("metric",), ("environment",)),
        "reports": (("participant",), ("proposition",), ("participant",)),
        "refers_to_current": (("participant",), ("discourse_reference",)),
        "does_not_endorse": (("participant",), ("proposition", "discourse_reference")),
        "self_reports": (("participant",), ("literal",), ("literal",)),
        "scoped_to": (("observation",), ("test_run",)),
        "corrects": (("participant",), ("proposition",), ("proposition",)),
        "unknown_causal_relation": (("policy",), ("observation",)),
        "not_independently_verified": (("proposition",)),
        "accepts": (("participant",), ("correction",)),
        "current_claim": (("participant",), ("proposition",)),
        "supersedes_for_current_use": (("proposition",), ("proposition",)),
        "retains_in_history": (("proposition",)),
        "preserves_as_open": (("causal_question",)),
        "clarifies_report": (("participant",), ("report",), ("participant",)),
        "incomplete": (("export",)),
        "qualifies": (("proposition",), ("export",)),
        "unresolved_magnitude": (("observation",)),
        "attributes_status": (("participant",), ("epistemic_status",), ("literal",)),
        "pending": (("epistemic_status",), ("export",)),
        "excludes": (("discourse_reference",), ("proposition",)),
    }
    alt_target_kinds = {
        "alt_disputed_status": "epistemic_status",
        "alt_other_run_coverage": "observation",
        "alt_current_claim_scope": "discourse_reference",
        "alt_measurement_target": "measurement_target",
    }
    for i, u in enumerate(updates, 1):
        req(u.get("id") == f"K{i}" and u.get("turn_id") == f"t{i}" and u.get("turn_id") in tids, "B: update order mismatch")
        req(u.get("speaker_id") in pids and u.get("parent_update_id") == (None if i == 1 else f"K{i-1}"), "B: invalid speaker/parent")
        introduced, conditions, alts = u.get("introduced_referents"), u.get("conditions"), u.get("alternatives")
        req(all(isinstance(x, list) for x in (introduced, conditions, alts)), "B: malformed update arrays")
        new = uniq([r.get("id") for r in introduced], f"B K{i} referents")
        req(not (new & seen_refs), "B: referent redeclared")
        req(all(isinstance(r.get("kind"), str) and r["kind"] for r in introduced),
            "B: every referent needs a declared kind")
        accessible = seen_refs | new
        kinds = {r["id"]: r["kind"] for prior in updates[:i] for r in prior["introduced_referents"]}
        for c in conditions:
            cid = c.get("id")
            req(isinstance(cid, str) and cid and cid not in seen_conditions, "B: duplicate condition")
            seen_conditions.add(cid)
            pred = c.get("predicate")
            args = c.get("arguments")
            req(pred in signatures and isinstance(args, list), "B: unknown predicate/invalid arguments")
            req(len(args) == len(signatures[pred]), f"B: wrong arity for {pred}")
            for arg, allowed_kinds in zip(args, signatures[pred]):
                req(isinstance(arg, dict) and len(arg) == 1, "B: argument must be typed")
                if "referent_id" in arg:
                    rid = arg["referent_id"]
                    req(isinstance(rid, str) and rid in accessible, "B: inaccessible or undeclared referent")
                    req(kinds.get(rid) in allowed_kinds, f"B: wrong referent type for {pred}")
                else:
                    literal = arg.get("literal")
                    req("literal" in arg and (literal is None or isinstance(literal, (str, int, float, bool))),
                        "B: literal must be a JSON scalar")
                    req("literal" in allowed_kinds, f"B: literal not allowed for {pred} argument")
        for a in alts:
            req(a.get("id") not in seen_alts and a.get("target_referent_id") in accessible, "B: duplicate or inaccessible alternative")
            req(isinstance(a.get("readings"), list) and len(a["readings"]) >= 2, "B: alternatives collapsed")
            req(kinds.get(a["target_referent_id"]) == alt_target_kinds.get(a["id"]),
                f"B: {a['id']} targets the wrong semantic referent kind")
            req(isinstance(a.get("question"), str) and a["question"], "B: alternative question required")
            seen_alts.add(a["id"])
        seen_refs |= new
    req(seen_alts == REQUIRED, "B: four alternatives missing/duplicated")
    preds = {c["predicate"] for u in updates for c in u["conditions"]}
    req({"unresolved_magnitude","not_independently_verified"} <= preds, "B: magnitude/evidence distinction missing")

def walk(v, node_ids, node_refs, turn_refs, participant_refs, strings):
    if isinstance(v, dict):
        if "node_id" in v:
            x = v["node_id"]
            req(isinstance(x, str) and x and x not in node_ids, "C: duplicate/invalid node_id")
            node_ids.add(x)
        for k, x in v.items():
            if k == "node_ref": node_refs.append(x)
            elif k == "turn_ref": turn_refs.append(x)
            elif k == "participant_ref": participant_refs.append(x)
            walk(x, node_ids, node_refs, turn_refs, participant_refs, strings)
    elif isinstance(v, list):
        for x in v: walk(x, node_ids, node_refs, turn_refs, participant_refs, strings)
    elif isinstance(v, str): strings.append(v)

def validate_c(doc):
    req(doc.get("schema_version") == "noema.b11.ast/0.1" and doc.get("case_id") == "B11" and doc.get("type") == "Dialogue", "C: invalid envelope")
    ps, ts, alts = doc.get("participants"), doc.get("turns"), doc.get("unresolved_alternatives")
    req(all(isinstance(x, list) for x in (ps, ts, alts)), "C: invalid arrays")
    pids = uniq([x.get("id") for x in ps], "C participants")
    tids = uniq([x.get("id") for x in ts], "C turns")
    req(pids == {"A","B","C"} and tids == {f"t{i}" for i in range(1,9)}, "C: participant/turn mismatch")
    for i, turn in enumerate(ts, 1):
        req(turn.get("id") == f"t{i}" and isinstance(turn.get("act"), dict) and
            isinstance(turn.get("speaker_ref"), dict) and
            turn["speaker_ref"].get("participant_ref") in pids,
            "C: invalid turn order, act, or speaker reference")
    nodes, nrefs, trefs, prefs, strings = set(), [], [], [], []
    walk(doc, nodes, nrefs, trefs, prefs, strings)
    req(set(nrefs) <= nodes and set(trefs) <= tids and set(prefs) <= pids, "C: unresolved typed reference")
    required = {"c_initial_causal_claim","c_run2_observation","c_unknown_causal_relation","c_incomplete_export_qualification","c_export2_evidence","c_unresolved_magnitude","c_attributed_disputed_status","c_measurement_target","c_current_claim_referent"}
    req(required <= nodes, "C: required stable node IDs missing")
    req(not any(re.search(r"t[1-8]\.", s) for s in strings), "C: dotted path references forbidden")
    alt_ids = uniq([a.get("id") for a in alts], "C alternatives")
    req(alt_ids == REQUIRED, "C: four alternatives must appear exactly once")
    node_types = {}
    def collect_types(value):
        if isinstance(value, dict):
            if isinstance(value.get("node_id"), str):
                node_types[value["node_id"]] = value.get("type")
            for child in value.values(): collect_types(child)
        elif isinstance(value, list):
            for child in value: collect_types(child)
    collect_types(doc)
    expected_alt_types = {
        "alt_disputed_status": "AttributedEpistemicLabel",
        "alt_other_run_coverage": "RecordedObservation",
        "alt_current_claim_scope": "AlternativeSet",
        "alt_measurement_target": "AlternativeTarget",
    }
    for a in alts:
        target = a.get("target_ref")
        req(isinstance(target, dict) and target.get("node_ref") in nodes, "C: alternative target unresolved")
        req(node_types.get(target["node_ref"]) == expected_alt_types[a["id"]],
            f"C: {a['id']} targets the wrong AST node type")
        req(isinstance(a.get("readings"), list) and len(a["readings"]) >= 2, "C: alternative readings collapsed")
    by_id = {t["id"]: t for t in ts}
    req(by_id["t3"]["act"]["replacement"]["evidence_status"] == "asserted_in_dialogue_not_independently_verified", "C: provenance missing")
    req(by_id["t6"]["act"]["consequence"]["target"]["type"] == "MagnitudeOf", "C: Turn 6 magnitude qualification altered")
    req({x["type"] for x in by_id["t7"]["additional_content"]["target"]["readings"]} == {"MagnitudeOf","BroaderMeasurementStatusOf"}, "C: Turn 7 ambiguity collapsed")
    req(by_id["t8"]["act"]["referent"]["selection"] == "unresolved", "C: Turn 8 ambiguity collapsed")

def load_fixture(name):
    return json.loads((Path(__file__).resolve().parent / name).read_text(encoding="utf-8"))
