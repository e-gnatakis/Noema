"""One-way independent fixture author; no graph adapter imports or inverse projection."""
import hashlib
import json
from pathlib import Path
import sys

PIN = "c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043"
# Explicit reference roles as read from the proposed checkpoint and graph grammar.
OBJECT_REFS = {
    "Participant": (), "Turn": ("speaker_id",), "SourceAnnotation": (),
    "TargetContext": (), "Proposition": (),
    "ClaimVersion": ("content_ref", "introduced_by", "source_turn"),
    "Observation": ("run_ref",), "TestRun": (),
    "Export": ("run_ref", "introduced_by", "source_turn",),
    "MeasurementAspect": (),
    "MagnitudeUnresolvedQualification": ("target_proposition_ref", "target_observation_ref", "evidence_ref", "source_turn"),
    "MeasurementMention": ("anchor_ref", "source_turn"),
    "BroaderMeasurementScopeDescriptor": ("anchored_to_mention",),
    "MeasurementTargetAlternatives": ("owner_ref", "source_turn"),
    "AttributedStatus": ("holder_id", "target_ref", "source_turn"),
    "DisputedStatusAlternatives": ("owner_ref", "source_turn"),
    "StatusCondition": ("status_ref", "evidence_ref", "source_turn"),
    "CorrectionEvent": ("author", "tracked_participant", "target_context_id", "old_version_ref", "proposed_replacement_ref", "source_turn"),
    "InitialCurrent": ("participant", "target_context_id", "version_ref"),
    "CurrentUseUpdate": ("participant", "target_context_id", "prior_version_ref", "new_version_ref", "source_turn", "correction_event_ref"),
    "ReportEvent": ("reporter", "source", "content_ref", "source_turn"),
    "CurrentReportEvent": ("reporter", "content_ref", "source_turn"),
    "OpenCausalQuestion": ("effect_ref", "introduced_at", "reaffirmed_at"),
    "ScopeAlternatives": ("owner_ref", "source_turn"),
    "CurrentReferentAlternatives": ("owner_ref", "source_turn"),
}
FACT_LITERAL_ROLES = {
    "causal_reduction_claim": ("policy_literal", "metric_literal", "scope_literal"),
    "self_reports_not_checked": ("domain",),
    "open_causal_question": ("status",),
    "causal_question_about": ("cause",),
    "status_attribution": ("label",),
    "status_condition": ("condition_kind",),
}
# All remaining arguments in the exact pinned fact inventory are typed references.
def key(obj):
    if "id" in obj: return obj["id"]
    if "turn_id" in obj: return obj["turn_id"]
    return "B11:initial:A:staging-reduction"

def kind(obj):
    if "type" in obj: return obj["type"]
    if "turn_id" in obj: return "Turn"
    return "InitialCurrent"

def source_key(src):
    return src["turn_id"] if src["kind"] == "turn" else src["annotation_id"]

def author(raw):
    assert hashlib.sha256(raw).hexdigest() == PIN
    canonical = json.loads(raw)
    nodes, edges, local = [], [], {}
    def node(k, t, attrs):
        assert k not in local
        # Chosen local IDs are independent of semantic identifiers.
        ident = f"n{len(nodes)+1:03}"
        local[k] = ident
        nodes.append({"id": ident, "kind": t, "canonical_key": k, "attributes": attrs})
    def edge(origin, target, role, t="role"):
        edges.append({"id": f"e{len(edges)+1:03}", "kind": t, "from": local[origin], "to": local[target], "role": role})
    for obj in canonical["objects"]:
        k, t = key(obj), kind(obj)
        skip = {"id", "turn_id", "type", "readings", "arguments"} | set(OBJECT_REFS[t])
        attrs = {f:v for f,v in obj.items() if f not in skip}
        if t == "Proposition":
            attrs.update({"arguments."+f:v for f,v in obj["arguments"].items() if f != "observation_ref"})
        node(k, t, attrs)
    for fact in canonical["facts"]:
        p=fact["predicate"]
        attrs={"predicate":p}
        attrs.update({"arguments."+f:v for f,v in fact["arguments"].items() if f in FACT_LITERAL_ROLES.get(p,())})
        node(fact["fact_id"],"Fact",attrs)
    for obj in canonical["objects"]:
        for r in obj.get("readings", []):
            node(r["reading_id"],"Reading",{"reading_label":r["reading_label"]})
    for obj in canonical["objects"]:
        k, t = key(obj), kind(obj)
        for f in OBJECT_REFS[t]:
            edge(k,obj[f],f)
        if t == "Proposition" and "observation_ref" in obj["arguments"]:
            edge(k,obj["arguments"]["observation_ref"],"arguments.observation_ref")
        for r in obj.get("readings", []):
            rid=r["reading_id"]
            edge(k,rid,"readings")
            if "target_ref" in r: edge(rid,r["target_ref"],"target_ref")
            for target in r.get("included_fact_refs",[]):edge(rid,target,"included_fact_refs")
    for item in canonical["object_origins"]:
        for src in item["origins"]:
            edge(item["object_key"],source_key(src),"origin","object_origin")
    for fact in canonical["facts"]:
        k,p=fact["fact_id"],fact["predicate"]
        for f,v in fact["arguments"].items():
            if f not in FACT_LITERAL_ROLES.get(p,()):edge(k,v,"arguments."+f)
        edge(k,source_key(fact["source"]),"source","fact_source")
    graph={"profile":"NOEMA-B11-GRAPH-CARRIER/0.1","case_id":"B11","nodes":nodes,"edges":edges}
    return graph

if __name__ == "__main__":
    raw=Path(sys.argv[1]).read_bytes()
    print(json.dumps(author(raw),ensure_ascii=False,indent=2))
