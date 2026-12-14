"""Dependency-free, closed-shape validators for the normalized B11 A-C fixtures."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIRED_ALTERNATIVES = {
    "alt_disputed_status": ["unresolved_pending_data", "actively_contested"],
    "alt_other_run_coverage": ["other_runs_checked", "other_run_results_not_established"],
    "alt_current_claim_scope": [
        "observation_plus_measurement_qualification",
        "observation_plus_measurement_qualification_plus_open_causal_question",
    ],
    "alt_measurement_target": ["magnitude_only", "broader_measurement_status"],
}
A_EFFECTS = {
    "none", "records_attribution", "records_non_endorsement", "records_evidence_boundary",
    "records_correction", "updates_current_discourse", "updates_commitment",
    "preserves_open_question", "records_acceptance", "qualifies_claim",
    "records_evidence_provenance", "preserves_history", "records_dependency",
    "records_reference", "updates_discourse_reference",
}
B_EFFECTS = {
    "none", "records_attribution", "records_commitment", "records_non_endorsement",
    "records_reference", "records_self_report", "records_correction",
    "preserves_open_question", "records_evidence_boundary", "records_acceptance",
    "updates_current_discourse", "preserves_history", "records_evidence_status",
    "qualifies_claim", "records_dependency", "updates_discourse_reference",
}
C_REGISTRY_FILE = "b11-candidate-c-type-registry-v0.1.json"
A_NODE_KINDS = {
    "acceptance_event", "causal_question", "correction_event", "discourse_reference",
    "discourse_update", "epistemic_status_attribution", "evidence_source",
    "measurement_target", "observation", "proposition", "qualification", "report",
    "test_run",
}


class CandidateValidationError(ValueError):
    """Raised when a B11 candidate or its registry violates the contract."""


def req(ok, message):
    if not ok:
        raise CandidateValidationError(message)


def exact_keys(obj, required, optional=(), label="object"):
    req(isinstance(obj, dict), f"{label}: expected object")
    required, optional = set(required), set(optional)
    missing = required - set(obj)
    extra = set(obj) - required - optional
    req(not missing, f"{label}: missing required fields {sorted(missing)}")
    req(not extra, f"{label}: unknown fields {sorted(extra)}")


def strings(values, label, nonempty=True):
    req(isinstance(values, list), f"{label}: expected array")
    req(all(isinstance(x, str) and (x or not nonempty) for x in values),
        f"{label}: expected string values")
    return values


def uniq(values, label):
    req(all(isinstance(x, str) and x for x in values), f"{label}: empty identifier")
    req(len(values) == len(set(values)), f"{label}: duplicate identifier")
    return set(values)


def strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CandidateValidationError(f"JSON: duplicate object key {key!r}")
        result[key] = value
    return result


def strict_json_loads(raw, label="JSON"):
    try:
        return json.loads(raw, object_pairs_hook=strict_pairs,
                          parse_constant=lambda value: (_ for _ in ()).throw(
                              CandidateValidationError(f"{label}: non-standard constant {value}")))
    except CandidateValidationError:
        raise
    except (TypeError, ValueError) as exc:
        raise CandidateValidationError(f"{label}: invalid JSON: {exc}") from exc


def load_json(path):
    return strict_json_loads(Path(path).read_text(encoding="utf-8"), str(path))


def load_registry(name):
    return load_json(ROOT / name)


def common(doc, candidate, schema):
    exact_keys(doc, {"candidate", "schema_version", "case_id", "participants", "turns"},
               {"nodes", "edges", "alternatives", "updates"}, f"{candidate} envelope")
    req(doc.get("candidate") == candidate and doc.get("schema_version") == schema and
        doc.get("case_id") == "B11", f"{candidate}: invalid envelope")
    ps, ts = doc.get("participants"), doc.get("turns")
    req(isinstance(ps, list) and isinstance(ts, list), f"{candidate}: invalid arrays")
    for p in ps:
        exact_keys(p, {"id", "type"}, label=f"{candidate} participant")
        req(p["type"] == "Participant", f"{candidate}: invalid participant type")
    for t in ts:
        exact_keys(t, {"id", "sequence", "speaker_id"}, label=f"{candidate} turn")
        req(type(t["sequence"]) is int, f"{candidate}: turn sequence must be integer")
    pids = uniq([x.get("id") for x in ps], f"{candidate} participants")
    tids = uniq([x.get("id") for x in ts], f"{candidate} turns")
    req(pids == {"A", "B", "C"} and tids == {f"t{i}" for i in range(1, 9)},
        f"{candidate}: participant/turn mismatch")
    for i, t in enumerate(ts, 1):
        req(t["id"] == f"t{i}" and t["sequence"] == i and t["speaker_id"] in pids,
            f"{candidate}: invalid turn order/speaker")
    return pids, tids


def validate_a_registry(registry):
    exact_keys(registry, {"registry_id", "status", "scope", "relations"}, label="A registry")
    req(registry["registry_id"] == "noema.b11.graph-relations/0.1" and
        registry["status"] == "proposed_b11_experimental_registry" and
        isinstance(registry["scope"], str) and registry["scope"],
        "A registry: invalid metadata")
    req(isinstance(registry["relations"], list) and registry["relations"],
        "A registry: relations must be a non-empty array")
    ids = []
    for item in registry["relations"]:
        exact_keys(item, {"id", "source_kinds", "target_kinds", "definition",
                          "commitment_effect", "direction"}, label="A relation entry")
        ids.append(item["id"])
        strings(item["source_kinds"], f"A relation {item['id']} source_kinds")
        strings(item["target_kinds"], f"A relation {item['id']} target_kinds")
        req(item["source_kinds"] and item["target_kinds"], f"A relation {item['id']}: empty endpoint kinds")
        req(isinstance(item["definition"], str) and item["definition"],
            f"A relation {item['id']}: definition required")
        req(isinstance(item["commitment_effect"], str) and item["commitment_effect"] in A_EFFECTS,
            f"A relation {item['id']}: unregistered commitment effect")
        req(item["direction"] == "source_to_target",
            f"A relation {item['id']}: invalid direction")
    uniq(ids, "A registry relation IDs")
    declared_endpoint_kinds = {
        kind for item in registry["relations"]
        for kind in item["source_kinds"] + item["target_kinds"]
    }
    allowed_endpoint_kinds = A_NODE_KINDS | {"participant", "turn"}
    req(declared_endpoint_kinds <= allowed_endpoint_kinds,
        "A registry: relation declares an unregistered endpoint kind")
    return {item["id"]: item for item in registry["relations"]}


def validate_a(doc):
    pids, tids = common(doc, "A", "noema.b11.graph/0.1")
    exact_keys(doc, {"candidate", "schema_version", "case_id", "participants", "turns",
                     "nodes", "edges", "alternatives"}, label="A envelope")
    nodes, edges, alts = doc["nodes"], doc["edges"], doc["alternatives"]
    req(all(isinstance(x, list) for x in (nodes, edges, alts)), "A: invalid arrays")
    for n in nodes:
        exact_keys(n, {"id", "kind"}, {"turn_id", "speaker_id", "attributes"}, "A node")
        req(isinstance(n["kind"], str) and n["kind"] in A_NODE_KINDS,
            f"A: unregistered node kind {n.get('kind')!r}")
        req("turn_id" not in n or n["turn_id"] is None or
            (isinstance(n["turn_id"], str) and n["turn_id"] in tids),
            "A: invalid node turn")
        req("speaker_id" not in n or n["speaker_id"] is None or
            (isinstance(n["speaker_id"], str) and n["speaker_id"] in pids),
            "A: invalid node speaker")
        if "attributes" in n:
            req(isinstance(n["attributes"], dict), "A: node attributes must be an object")
            allowed_attrs = {"assertion_basis", "independent_verification", "qualification", "consequence"}
            req(set(n["attributes"]) <= allowed_attrs, f"A node {n['id']}: unknown attributes")
            allowed_values = {
                "assertion_basis": {"participant_assertion_only"},
                "independent_verification": {"not_established"},
                "qualification": {"run_2_export_incomplete"},
                "consequence": {"magnitude_unresolved"},
            }
            req(all(value in allowed_values[key] for key, value in n["attributes"].items()),
                f"A node {n['id']}: invalid attribute value")
    nids = uniq([x.get("id") for x in nodes], "A nodes")
    registry = validate_a_registry(load_registry("b11-candidate-a-relation-registry-v0.1.json"))
    endpoints = nids | pids | tids
    for e in edges:
        exact_keys(e, {"id", "source_id", "relation", "target_id", "asserted_at_turn"}, label="A edge")
        req(isinstance(e["source_id"], str) and isinstance(e["target_id"], str) and
            e["source_id"] in endpoints and e["target_id"] in endpoints,
            "A: undeclared edge endpoint")
        req(isinstance(e["relation"], str) and e["relation"] in registry and
            isinstance(e["asserted_at_turn"], str) and e["asserted_at_turn"] in tids,
            "A: invalid relation/turn")
    uniq([e["id"] for e in edges], "A edges")
    kinds = {n["id"]: n["kind"] for n in nodes}
    kinds.update({p: "participant" for p in pids})
    kinds.update({t: "turn" for t in tids})
    for e in edges:
        spec = registry[e["relation"]]
        req(kinds[e["source_id"]] in spec["source_kinds"] and
            kinds[e["target_id"]] in spec["target_kinds"],
            f"A: incompatible endpoint kinds for {e['relation']}")
    alt_ids = uniq([a.get("id") for a in alts], "A alternatives")
    req(alt_ids == set(REQUIRED_ALTERNATIVES), "A: four alternatives must appear exactly once")
    expected_kinds = {
        "alt_disputed_status": "epistemic_status_attribution",
        "alt_other_run_coverage": "observation",
        "alt_current_claim_scope": "discourse_reference",
        "alt_measurement_target": "measurement_target",
    }
    for a in alts:
        exact_keys(a, {"id", "introduced_at_turn", "target_id", "question", "readings"},
                   label="A alternative")
        req(isinstance(a["introduced_at_turn"], str) and a["introduced_at_turn"] in tids and
            isinstance(a["target_id"], str) and a["target_id"] in nids,
            f"A: unresolved alternative {a['id']} has invalid turn/target")
        req(isinstance(a["question"], str) and a["question"],
            f"A: alternative {a['id']} needs a question")
        req(a["readings"] == REQUIRED_ALTERNATIVES[a["id"]],
            f"A: alternative {a['id']} readings differ from the B11 contract")
        req(kinds[a["target_id"]] == expected_kinds[a["id"]],
            f"A: {a['id']} targets the wrong semantic node kind")
    req({"claim_1", "claim_2", "question_1", "claim_3", "status_1",
         "current_claim_ref_1", "measurement_target_1"} <= nids, "A: required nodes missing")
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


def validate_b_registry(registry):
    exact_keys(registry, {"registry_id", "status", "scope", "argument_encoding",
                         "referent_kinds", "predicates"}, label="B registry")
    req(registry["registry_id"] == "noema.b11.drs-predicates/0.1" and
        registry["status"] == "proposed_b11_experimental_registry" and
        isinstance(registry["scope"], str) and registry["scope"],
        "B registry: invalid metadata")
    enc = registry["argument_encoding"]
    exact_keys(enc, {"referent", "literal"}, label="B argument_encoding")
    exact_keys(enc["referent"], {"required_key"}, label="B referent encoding")
    exact_keys(enc["literal"], {"required_key", "allowed_json_types"}, label="B literal encoding")
    req(enc["referent"]["required_key"] == "referent_id" and
        enc["literal"]["required_key"] == "literal" and
        enc["literal"]["allowed_json_types"] == ["string", "number", "boolean", "null"],
        "B registry: unsupported argument encoding")
    strings(registry["referent_kinds"], "B registry referent_kinds")
    uniq(registry["referent_kinds"], "B registry referent kinds")
    req(isinstance(registry["predicates"], list) and registry["predicates"],
        "B registry: predicates must be a non-empty array")
    ids = []
    all_referent_kinds = set()
    for pred in registry["predicates"]:
        exact_keys(pred, {"id", "arity", "signature", "definition", "commitment_effect"},
                   label="B predicate")
        ids.append(pred["id"])
        req(isinstance(pred["signature"], list),
            f"B predicate {pred['id']}: signature must be an array")
        req(type(pred["arity"]) is int and pred["arity"] == len(pred["signature"]),
            f"B predicate {pred['id']}: arity/signature mismatch")
        req(isinstance(pred["definition"], str) and pred["definition"],
            f"B predicate {pred['id']}: definition required")
        req(isinstance(pred["commitment_effect"], str) and pred["commitment_effect"] in B_EFFECTS,
            f"B predicate {pred['id']}: unknown commitment effect")
        positions = []
        for arg in pred["signature"]:
            exact_keys(arg, {"position", "argument_type"},
                       {"allowed_referent_kinds", "literal_type"},
                       f"B predicate {pred['id']} signature")
            req(type(arg["position"]) is int, f"B predicate {pred['id']}: position must be integer")
            positions.append(arg["position"])
            if arg["argument_type"] == "referent":
                exact_keys(arg, {"position", "argument_type", "allowed_referent_kinds"},
                           label=f"B predicate {pred['id']} referent signature")
                strings(arg["allowed_referent_kinds"], "allowed referent kinds")
                req(arg["allowed_referent_kinds"], "B: empty allowed referent kinds")
            elif arg["argument_type"] == "literal":
                exact_keys(arg, {"position", "argument_type", "literal_type"},
                           label=f"B predicate {pred['id']} literal signature")
                req(isinstance(arg["literal_type"], str) and
                    arg["literal_type"] in {"string", "number", "boolean", "null"},
                    f"B predicate {pred['id']}: invalid literal type")
            else:
                req(False, f"B predicate {pred['id']}: invalid argument_type")
        req(positions == list(range(1, pred["arity"] + 1)),
            f"B predicate {pred['id']}: signature positions must be contiguous")
    uniq(ids, "B registry predicate IDs")
    declared_kinds = set(registry["referent_kinds"])
    used_kinds = {
        kind for predicate in registry["predicates"] for argument in predicate["signature"]
        for kind in argument.get("allowed_referent_kinds", [])
    }
    req(used_kinds <= declared_kinds, "B registry: predicate references undeclared referent kinds")
    return {item["id"]: item for item in registry["predicates"]}, declared_kinds


def validate_b(doc):
    pids, tids = common(doc, "B", "noema.b11.drs/0.1")
    exact_keys(doc, {"candidate", "schema_version", "case_id", "participants", "turns", "updates"},
               label="B envelope")
    updates = doc["updates"]
    req(isinstance(updates, list) and len(updates) == 8, "B: exactly eight updates required")
    signatures, registered_kinds = validate_b_registry(
        load_registry("b11-candidate-b-predicate-registry-v0.1.json"))
    seen_refs, seen_conditions, seen_alts = set(), set(), set()
    kinds = {}
    turn_speakers = {turn["id"]: turn["speaker_id"] for turn in doc["turns"]}
    for i, u in enumerate(updates, 1):
        exact_keys(u, {"id", "turn_id", "speaker_id", "parent_update_id",
                       "introduced_referents", "conditions", "alternatives"}, label=f"B K{i}")
        req(u["id"] == f"K{i}" and isinstance(u["turn_id"], str) and
            u["turn_id"] == f"t{i}" and u["turn_id"] in tids,
            "B: update order mismatch")
        req(isinstance(u["speaker_id"], str) and u["speaker_id"] in pids and
            u["speaker_id"] == turn_speakers[u["turn_id"]] and
            u["parent_update_id"] == (None if i == 1 else f"K{i-1}"),
            "B: invalid speaker/parent")
        introduced, conditions, alts = u["introduced_referents"], u["conditions"], u["alternatives"]
        req(all(isinstance(x, list) for x in (introduced, conditions, alts)),
            f"B K{i}: malformed update arrays")
        for r in introduced:
            exact_keys(r, {"id", "kind"}, label=f"B K{i} referent")
            req(isinstance(r["kind"], str) and r["kind"] in registered_kinds,
                f"B: unregistered referent kind {r['kind']!r}")
        new = uniq([r.get("id") for r in introduced], f"B K{i} referents")
        req(not (new & seen_refs), "B: referent redeclared")
        kinds.update({r["id"]: r["kind"] for r in introduced})
        accessible = seen_refs | new
        for c in conditions:
            exact_keys(c, {"id", "predicate", "arguments"}, label=f"B K{i} condition")
            cid = c["id"]
            req(isinstance(cid, str) and cid and cid not in seen_conditions,
                "B: duplicate condition")
            seen_conditions.add(cid)
            pred, args = c["predicate"], c["arguments"]
            req(isinstance(pred, str) and pred in signatures and isinstance(args, list),
                "B: unknown predicate/invalid arguments")
            spec = signatures[pred]
            req(len(args) == spec["arity"], f"B: wrong arity for {pred}")
            for arg, signature in zip(args, spec["signature"]):
                req(isinstance(arg, dict) and len(arg) == 1, "B: argument must have exactly one typed key")
                if "referent_id" in arg:
                    rid = arg["referent_id"]
                    req(signature["argument_type"] == "referent", f"B: referent not allowed for {pred}")
                    req(isinstance(rid, str) and rid in accessible,
                        "B: inaccessible or undeclared referent")
                    req(kinds.get(rid) in signature["allowed_referent_kinds"],
                        f"B: wrong referent type for {pred}")
                else:
                    req("literal" in arg and signature["argument_type"] == "literal",
                        f"B: literal not allowed for {pred}")
                    literal = arg["literal"]
                    actual = ("boolean" if isinstance(literal, bool) else
                              "null" if literal is None else
                              "number" if isinstance(literal, (int, float)) else
                              "string" if isinstance(literal, str) else "invalid")
                    req(actual == signature["literal_type"], f"B: wrong literal type for {pred}")
        for a in alts:
            exact_keys(a, {"id", "target_referent_id", "question", "readings"},
                       label=f"B K{i} alternative")
            req(isinstance(a["id"], str) and a["id"] not in seen_alts and
                isinstance(a["target_referent_id"], str) and a["target_referent_id"] in accessible,
                "B: duplicate or inaccessible alternative")
            req(a["id"] in REQUIRED_ALTERNATIVES and
                a["readings"] == REQUIRED_ALTERNATIVES[a["id"]],
                f"B: alternative {a['id']} readings differ from B11 contract")
            target_kinds = {
                "alt_disputed_status": "epistemic_status",
                "alt_other_run_coverage": "observation",
                "alt_current_claim_scope": "discourse_reference",
                "alt_measurement_target": "measurement_target",
            }
            req(kinds.get(a["target_referent_id"]) == target_kinds[a["id"]],
                f"B: {a['id']} targets the wrong semantic referent kind")
            req(isinstance(a["question"], str) and a["question"],
                "B: alternative question required")
            seen_alts.add(a["id"])
        seen_refs |= new
    req(seen_alts == set(REQUIRED_ALTERNATIVES), "B: four alternatives missing/duplicated")
    preds = {c["predicate"] for u in updates for c in u["conditions"]}
    req({"unresolved_magnitude", "not_independently_verified"} <= preds,
        "B: magnitude/evidence distinction missing")


def validate_c_registry(registry):
    exact_keys(registry, {"registry_id", "status", "scope", "types"}, label="C type registry")
    req(registry["registry_id"] == "noema.b11.ast-types/0.1" and
        registry["status"] == "proposed_b11_experimental_registry" and
        isinstance(registry["scope"], str) and registry["scope"],
        "C registry: invalid metadata")
    req(isinstance(registry["types"], list) and registry["types"],
        "C registry: types must be a non-empty array")
    ids = []
    for item in registry["types"]:
        exact_keys(item, {"id", "required_fields", "optional_fields", "category", "description", "field_types"},
                   {"reference_constraints", "child_type_constraints", "array_reference_constraints"}, label="C type entry")
        ids.append(item["id"])
        strings(item["required_fields"], f"C type {item['id']} required_fields")
        strings(item["optional_fields"], f"C type {item['id']} optional_fields")
        req(not (set(item["required_fields"]) & set(item["optional_fields"])),
            f"C type {item['id']}: required/optional fields overlap")
        req(isinstance(item["field_types"], dict) and
            set(item["field_types"]) == set(item["required_fields"]) | set(item["optional_fields"]),
            f"C type {item['id']}: field_types must describe every declared field")
        req(all(isinstance(value, str) and value in
                {"string", "boolean", "integer", "number", "object", "array"}
                for value in item["field_types"].values()),
            f"C type {item['id']}: unsupported field type")
        req(isinstance(item["category"], str) and item["category"] in {"act", "node", "value"},
            f"C type {item['id']}: invalid category")
        req((item["category"] == "node" and "node_id" in item["required_fields"]) or
            (item["category"] != "node" and "node_id" not in item["required_fields"]),
            f"C type {item['id']}: node_id requirement inconsistent with category")
        req(isinstance(item["description"], str) and item["description"],
            f"C type {item['id']}: description required")
        for constraint in item.get("reference_constraints", []):
            exact_keys(constraint, {"field", "namespace", "allowed_target_types"},
                       label=f"C type {item['id']} reference constraint")
            req(isinstance(constraint["field"], str) and constraint["field"],
                f"C type {item['id']}: invalid reference constraint field")
            req(isinstance(constraint["namespace"], str) and
                constraint["namespace"] in {"node", "turn", "participant"},
                f"C type {item['id']}: invalid reference namespace")
            strings(constraint["allowed_target_types"], "C allowed target types")
            req((constraint["namespace"] == "node" and constraint["allowed_target_types"]) or
                (constraint["namespace"] != "node" and not constraint["allowed_target_types"]),
                f"C type {item['id']}: invalid allowed_target_types for namespace")
        for constraint in item.get("child_type_constraints", []):
            exact_keys(constraint, {"field", "allowed_types"}, {"optional"},
                       label=f"C type {item['id']} child type constraint")
            req("optional" not in constraint or isinstance(constraint["optional"], bool),
                f"C type {item['id']}: child constraint optional must be boolean")
            req(isinstance(constraint["field"], str) and constraint["field"],
                f"C type {item['id']}: invalid child constraint field")
            strings(constraint["allowed_types"], "C child allowed types")
            req(constraint["allowed_types"], f"C type {item['id']}: empty child type constraint")
        for constraint in item.get("array_reference_constraints", []):
            exact_keys(constraint, {"field", "namespace", "allowed_target_types"},
                       label=f"C type {item['id']} array reference constraint")
            req(isinstance(constraint["field"], str) and constraint["field"],
                f"C type {item['id']}: invalid array reference field")
            req(isinstance(constraint["namespace"], str) and
                constraint["namespace"] in {"node", "turn", "participant"},
                f"C type {item['id']}: invalid array reference namespace")
            strings(constraint["allowed_target_types"], "C array allowed target types")
            req((constraint["namespace"] == "node" and constraint["allowed_target_types"]) or
                (constraint["namespace"] != "node" and not constraint["allowed_target_types"]),
                f"C type {item['id']}: invalid array target types")
    uniq(ids, "C type IDs")
    known = set(ids)
    for item in registry["types"]:
        for constraint in item.get("reference_constraints", []):
            req(constraint["field"] in set(item["required_fields"]) | set(item["optional_fields"]),
                f"C type {item['id']}: reference constraint names an undeclared field")
            req(set(constraint["allowed_target_types"]) <= known,
                f"C type {item['id']}: reference constraint names an unknown target type")
        for constraint in item.get("child_type_constraints", []):
            req(constraint["field"] in set(item["required_fields"]) | set(item["optional_fields"]),
                f"C type {item['id']}: child constraint names an undeclared field")
            req(set(constraint["allowed_types"]) <= known,
                f"C type {item['id']}: child constraint names an unknown type")
        for constraint in item.get("array_reference_constraints", []):
            req(constraint["field"] in set(item["required_fields"]) | set(item["optional_fields"]),
                f"C type {item['id']}: array reference constraint names an undeclared field")
            req(set(constraint["allowed_target_types"]) <= known,
                f"C type {item['id']}: array reference constraint names an unknown type")
    return {item["id"]: item for item in registry["types"]}


def validate_c(doc):
    exact_keys(doc, {"schema_version", "case_id", "type", "participants", "turns",
                     "unresolved_alternatives"}, label="C envelope")
    req(doc["schema_version"] == "noema.b11.ast/0.1" and
        doc["case_id"] == "B11" and doc["type"] == "Dialogue", "C: invalid envelope")
    ps, ts, alts = doc["participants"], doc["turns"], doc["unresolved_alternatives"]
    req(all(isinstance(x, list) for x in (ps, ts, alts)), "C: invalid arrays")
    for p in ps:
        exact_keys(p, {"id", "type"}, label="C participant")
        req(p["type"] == "Participant", "C: invalid participant type")
    for t in ts:
        exact_keys(t, {"id", "speaker_ref", "act"}, {"additional_content"}, "C turn")
    for a in alts:
        exact_keys(a, {"id", "target_ref", "readings"}, label="C alternative")
    pids = uniq([x.get("id") for x in ps], "C participants")
    tids = uniq([x.get("id") for x in ts], "C turns")
    req(pids == {"A", "B", "C"} and tids == {f"t{i}" for i in range(1, 9)},
        "C: participant/turn mismatch")
    for i, turn in enumerate(ts, 1):
        req(turn.get("id") == f"t{i}", "C: turns must be ordered t1 through t8")
    types = validate_c_registry(load_registry(C_REGISTRY_FILE))
    definitions = validate_c_objects(doc, types, pids, tids)
    req(set(definitions) >= {
        "c_initial_causal_claim", "c_run2_observation", "c_unknown_causal_relation",
        "c_incomplete_export_qualification", "c_export2_evidence", "c_unresolved_magnitude",
        "c_attributed_disputed_status", "c_measurement_target", "c_current_claim_referent",
    }, "C: required stable node IDs missing")
    expected = {
        "alt_disputed_status": ("c_attributed_disputed_status", "AttributedEpistemicLabel"),
        "alt_other_run_coverage": ("c_run2_observation", "RecordedObservation"),
        "alt_current_claim_scope": ("c_current_claim_referent", "AlternativeSet"),
        "alt_measurement_target": ("c_measurement_target", "AlternativeTarget"),
    }
    alt_ids = uniq([a.get("id") for a in alts], "C alternatives")
    req(alt_ids == set(REQUIRED_ALTERNATIVES), "C: four alternatives must appear exactly once")
    for a in alts:
        exact_keys(a, {"id", "target_ref", "readings"}, label="C alternative")
        req(isinstance(a["target_ref"], dict) and set(a["target_ref"]) == {"node_ref"},
            f"C: {a['id']} requires a typed node target")
        node_id, expected_type = expected[a["id"]]
        req(a["target_ref"]["node_ref"] == node_id and
            definitions.get(node_id, {}).get("type") == expected_type,
            f"C: {a['id']} targets the wrong AST node/type")
        req(a["readings"] == REQUIRED_ALTERNATIVES[a["id"]],
            f"C: {a['id']} readings differ from B11 contract")
    by_id = {t["id"]: t for t in ts}
    req(by_id["t3"]["act"]["replacement"]["evidence_status"] ==
        "asserted_in_dialogue_not_independently_verified", "C: provenance missing")
    req(by_id["t6"]["act"]["consequence"]["target"]["type"] == "MagnitudeOf",
        "C: Turn 6 magnitude qualification altered")
    req({x["type"] for x in by_id["t7"]["additional_content"]["target"]["readings"]} ==
        {"MagnitudeOf", "BroaderMeasurementStatusOf"}, "C: Turn 7 ambiguity collapsed")
    req(by_id["t8"]["act"]["referent"]["selection"] == "unresolved",
        "C: Turn 8 ambiguity collapsed")


def validate_c_objects(doc, types, pids, tids):
    """Validate all typed objects, closed untyped wrappers, and contextual node-ref types."""
    definitions = {}
    refs = []
    constrained_refs = []

    def visit(value, context="root"):
        if isinstance(value, list):
            child_context = {
                "participants": "participant", "turns": "turn",
                "unresolved_alternatives": "alternative", "excludes": "reference",
                "readings": "reading",
            }.get(context, "value")
            for child in value:
                visit(child, child_context)
            return
        if not isinstance(value, dict):
            return
        if context == "root":
            exact_keys(value, {"schema_version", "case_id", "type", "participants",
                               "turns", "unresolved_alternatives"}, label="C envelope")
            for key, child in value.items():
                if key != "type":
                    visit(child, key)
            return
        if "type" in value:
            type_id = value["type"]
            req(isinstance(type_id, str) and type_id in types, f"C: unregistered AST type {type_id!r}")
            spec = types[type_id]
            required = {"type"} | set(spec["required_fields"])
            optional = set(spec["optional_fields"])
            exact_keys(value, required, optional, f"C {type_id}")
            for field, expected_type in spec["field_types"].items():
                if field not in value:
                    continue
                actual = value[field]
                valid = {
                    "string": lambda x: isinstance(x, str),
                    "boolean": lambda x: isinstance(x, bool),
                    "integer": lambda x: type(x) is int,
                    "number": lambda x: type(x) in (int, float),
                    "object": lambda x: isinstance(x, dict),
                    "array": lambda x: isinstance(x, list),
                }[expected_type](actual)
                req(valid, f"C {type_id}.{field}: expected {expected_type}")
            for constraint in spec.get("child_type_constraints", []):
                if constraint.get("optional") and constraint["field"] not in value:
                    continue
                child = value.get(constraint["field"])
                allowed = set(constraint["allowed_types"])
                if isinstance(child, list):
                    req(all(isinstance(x, dict) and x.get("type") in allowed for x in child),
                        f"C {type_id}.{constraint['field']}: invalid child type")
                else:
                    req(isinstance(child, dict) and child.get("type") in allowed,
                        f"C {type_id}.{constraint['field']}: invalid child type")
            for constraint in spec.get("reference_constraints", []):
                ref_value = value.get(constraint["field"])
                expected_key = {"node": "node_ref", "turn": "turn_ref",
                                "participant": "participant_ref"}[constraint["namespace"]]
                req(isinstance(ref_value, dict) and set(ref_value) == {expected_key},
                    f"C {type_id}.{constraint['field']}: wrong reference namespace")
                constrained_refs.append((expected_key, ref_value[expected_key],
                                          set(constraint["allowed_target_types"]),
                                          f"{type_id}.{constraint['field']}"))
            for constraint in spec.get("array_reference_constraints", []):
                ref_values = value.get(constraint["field"])
                expected_key = {"node": "node_ref", "turn": "turn_ref",
                                "participant": "participant_ref"}[constraint["namespace"]]
                req(isinstance(ref_values, list), f"C {type_id}.{constraint['field']}: expected array")
                for ref_value in ref_values:
                    req(isinstance(ref_value, dict) and set(ref_value) == {expected_key},
                        f"C {type_id}.{constraint['field']}: wrong reference namespace")
                    constrained_refs.append((expected_key, ref_value[expected_key],
                                              set(constraint["allowed_target_types"]),
                                              f"{type_id}.{constraint['field']}[]"))
            if spec["category"] == "node":
                req(isinstance(value.get("node_id"), str) and value["node_id"],
                    f"C {type_id}: stable node_id required")
                req(value["node_id"] not in definitions, "C: duplicate node_id")
                definitions[value["node_id"]] = value
            for key, child in value.items():
                if key != "type":
                    visit(child, key)
            return
        if any(k in value for k in ("node_ref", "turn_ref", "participant_ref")):
            req(len(value) == 1, "C: typed reference must contain exactly one reference key")
            key, target = next(iter(value.items()))
            req(isinstance(target, str) and target, f"C: invalid {key}")
            refs.append((key, target))
            return
        if context == "root":
            exact_keys(value, {"schema_version", "case_id", "type", "participants",
                               "turns", "unresolved_alternatives"}, label="C envelope")
        elif context == "participant":
            exact_keys(value, {"id", "type"}, label="C participant")
        elif context == "turn":
            exact_keys(value, {"id", "speaker_ref", "act"}, {"additional_content"}, "C turn")
            req(value.get("id") in tids, "C: unknown turn")
        elif context == "commitment":
            exact_keys(value, {"holder_ref", "status"}, label="C commitment")
        elif context == "alternative":
            exact_keys(value, {"id", "target_ref", "readings"}, label="C alternative")
        else:
            req(False, f"C: untyped object is not allowed at {context}")
        for key, child in value.items():
            visit(child, key)

    visit(doc)
    for key, target in refs:
        if key == "node_ref":
            req(target in definitions, f"C: unresolved node reference {target}")
        elif key == "turn_ref":
            req(target in tids, f"C: unresolved turn reference {target}")
        elif key == "participant_ref":
            req(target in pids, f"C: unresolved participant reference {target}")
    required_nodes = {
        "c_initial_causal_claim", "c_run2_observation", "c_unknown_causal_relation",
        "c_incomplete_export_qualification", "c_export2_evidence", "c_unresolved_magnitude",
        "c_attributed_disputed_status", "c_measurement_target", "c_current_claim_referent",
    }
    req(required_nodes <= set(definitions), "C: required stable node IDs missing")
    node_types = {node_id: value["type"] for node_id, value in definitions.items()}
    for key, target, allowed_types, label in constrained_refs:
        if key == "node_ref":
            req(target in definitions and node_types.get(target) in allowed_types,
                f"C: {label} must target one of {sorted(allowed_types)}")
        elif key == "turn_ref":
            req(target in tids, f"C: {label} must target a declared turn")
        else:
            req(target in pids, f"C: {label} must target a declared participant")
    current = definitions["c_current_claim_referent"]
    readings = current.get("readings", [])
    req(len(readings) == 2 and
        all(r.get("base", {}).get("node_ref") == "c_run2_observation" and
            r.get("qualification", {}).get("node_ref") == "c_incomplete_export_qualification"
            for r in readings),
        "C: current-claim alternatives must share the observation and qualification")
    req(readings[0]["type"] == "QualifiedClaim" and
        readings[1]["type"] == "QualifiedClaimWithOpenCausalQuestion" and
        readings[1].get("open_question_ref", {}).get("node_ref") == "c_unknown_causal_relation",
        "C: current-claim alternative readings are not the B11 readings")
    return definitions


def load_fixture(name):
    return load_json(ROOT / name)
