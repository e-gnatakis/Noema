"""Pre-register exact local carrier cases without importing an adapter."""
import copy,hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
GOLD_SHA="c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043"
def encode(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def normalized(g):
    x=copy.deepcopy(g);x["objects"].sort(key=lambda o:o.get("id",o.get("turn_id","B11:initial:A:staging-reduction")));x["facts"].sort(key=lambda f:f["fact_id"]);x["object_origins"].sort(key=lambda o:o["object_key"])
    for o in x["objects"]:
        if "readings"in o:
            o["readings"].sort(key=lambda r:r["reading_id"])
            for r in o["readings"]:
                if "included_fact_refs"in r:r["included_fact_refs"].sort()
    for o in x["object_origins"]:o["origins"].sort(key=encode)
    return x
def freeze():
    raw=(HERE.parent/"b11-canonical-01/author-canonical-case.json").read_bytes();assert digest(raw)==GOLD_SHA;gold=json.loads(raw)
    expected={"original":gold}
    x=copy.deepcopy(gold);x["facts"]=[f for f in x["facts"]if f["fact_id"]!="B11:fact:recorded-scope-limit"];expected["omitted"]=x
    x=copy.deepcopy(gold);next(f for f in x["facts"]if f["fact_id"]=="B11:fact:recorded-scope-limit")["arguments"]["proposition"]="P1";expected["wrong_role"]=x
    x=copy.deepcopy(gold);next(o for o in x["object_origins"]if o["object_key"]=="P2")["origins"]=[{"kind":"turn","turn_id":"t4"}];expected["wrong_origin"]=x
    hashes={k:digest(encode(normalized(x)))for k,x in expected.items()}
    representations=("graph","drt","ast");pins={};selectors={}
    wrong={"graph":"wrong_scope_limit_proposition","drt":"wrong_d16_proposition","ast":"wrong_d16_proposition"}
    origin={"graph":"object_origin_wrong_valid_turn","drt":"valid_wrong_origin","ast":"wrong_valid_origin"}
    broken={"graph":"dangling_edge","drt":"broken_order","ast":"wrong_speaker"}
    stage={"original":"ACCEPTED","omitted":"canonical_positive_completeness","wrong_role":"canonical_roles","wrong_origin":"canonical_source_origins"}
    for n in representations:
        d=HERE.parent/("b11-"+n+"-01");raw=(d/("author-"+n+".json")).read_bytes();inv=(d/(n+"-mutation-inventory.json")).read_bytes()
        pins[n]=dict(author_sha256=digest(raw),author_bytes=len(raw),mutation_inventory_sha256=digest(inv))
        rows={r["name"]:r for r in json.loads(inv)["cases"]}
        selectors[n]={"original":dict(selector="RAW_AUTHOR",input_sha256=digest(raw),input_bytes=len(raw),projection_sha256=hashes["original"],verdict=stage["original"])}
        for label,selector in {"omitted":"missing_fact:B11:fact:recorded-scope-limit","wrong_role":wrong[n],"wrong_origin":origin[n],"broken":broken[n]}.items():
            r=rows[selector];assert(r["required_failed_stage"]==stage[label]if label!="broken"else not r["required_failed_stage"].startswith("canonical_"))
            selectors[n][label]=dict(selector=selector,input_sha256=r["input_sha256"],input_bytes=r["input_bytes"],projection_sha256=hashes.get(label),verdict=r["required_failed_stage"])
    cases=[]
    for name,labels in [
        ("all_originals",("original",)*3),("all_omit_recording_scope",("omitted",)*3),
        ("all_wrong_recording_scope_role",("wrong_role",)*3),("all_wrong_object_origin",("wrong_origin",)*3),
        ("mixed_wrong_role",("original","wrong_role","original")),("mixed_all_distinct",("omitted","original","wrong_role")),
        ("all_carriers_broken",("broken",)*3),("mixed_broken",("original","broken","original"))]:
        arms={n:selectors[n][label]for n,label in zip(representations,labels)}
        pairs={}
        for i,a in enumerate(representations):
            for b in representations[i+1:]:
                v,w=arms[a]["projection_sha256"],arms[b]["projection_sha256"]
                pairs[a+"__"+b]="NOT_EVALUATED"if None in(v,w)else"EQUAL"if v==w else"DIFFERENT"
        cases.append(dict(name=name,arms=arms,expected_pairwise=pairs,expected_all_equal="NOT_EVALUATED"if any(x["projection_sha256"]is None for x in arms.values())else"EQUAL"if len({x["projection_sha256"]for x in arms.values()})==1 else"DIFFERENT"))
    return dict(profile="NOEMA-B11-CROSS-CARRIER-PLAN/0.1",canonical_author_sha256=GOLD_SHA,expected_projection_hashes=hashes,carrier_pins=pins,method="Pin existing independent authored carriers and earlier precode mutation inputs; derive expected canonical hashes solely from reviewed author fixture and explicit single mutations, no adapter imports. Pairwise equality is separate from canonical source-fidelity membership and local carrier trace.",cases=cases)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
