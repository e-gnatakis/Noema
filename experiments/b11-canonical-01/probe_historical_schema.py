"""Diagnostic only: verify the exact historical, unaccepted JSON Schema's gaps."""
import argparse,hashlib,json
from pathlib import Path
import jsonschema
SHA="e8d75da32793adbb8c7f96d94a7f179e55aeb1326831de55f8993f3c2dc8ecf4"
def run(raw):
    if hashlib.sha256(raw).hexdigest()!=SHA:raise ValueError("historical schema pin mismatch")
    schema=json.loads(raw);jsonschema.Draft202012Validator.check_schema(schema);v=jsonschema.Draft202012Validator(schema)
    p={"fact_id":"B11:fact:x","candidate":"A","carrier_ids":["ghost"],"source_turns":[]}
    def case(objs,facts=None):return {"schema_version":"noema.b11.projected-facts/0.1","case_id":"B11","objects":objs,"facts":facts or [],"provenance":[p]}
    o={"id":"O2","type":"Observation","run_ref":"RUN2"}
    inline={**o,"asserted_by":"C","source_turn":"t3"}
    t={"id":"T7","type":"MeasurementTargetAlternatives","owner_ref":"M7","selection_state":"unresolved","selected_reading":None,"readings":[{"reading_id":"B11:T7:magnitude_only","reading_label":"magnitude_only","target_ref":"MAG2"},{"reading_id":"B11:T7:broader_measurement_status","reading_label":"broader_measurement_status","target_ref":"BMS7"}]}
    u=json.loads(json.dumps(t));u["readings"][0]["target_ref"]="BMS7"
    d=json.loads(json.dumps(t));d["readings"][1]["reading_id"]=d["readings"][0]["reading_id"]
    f={"fact_id":"B11:fact:owner","predicate":"alternative_set_owner","arguments":{"set_id":"T7","owner_ref":"B"},"source":{"kind":"turn","turn_id":"t8"}}
    probes=[("empty_and_ghost_provenance",case([])),("observation_defs_shape",case([o])),("observation_inline_shape",case([inline])),("t7_inline_without_turn",case([t])),("t7_defs_with_turn",case([{**t,"source_turn":"t7"}])),("t7_wrong_target_pairing",case([u])),("t7_duplicate_reading_id",case([d])),("wrong_owner_and_source",case([t],[f])),("duplicate_observation_id",case([inline,inline]))]
    return {"schema_sha256":SHA,"schema_compiles":True,"probes":[{"name":n,"schema_accepts":v.is_valid(x)} for n,x in probes]}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("historical_schema",type=Path);a=p.parse_args();print(json.dumps(run(a.historical_schema.read_bytes()),indent=2))
