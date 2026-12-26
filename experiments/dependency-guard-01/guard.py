"""Optional explicit conflict-aware dependency policy; raw discourse untouched."""
import hashlib,importlib.util,sys
from pathlib import Path
HERE=Path(__file__).parent
PROFILE="NOEMA-DEPENDENCY-GUARD/0.1"
def load(name,rel):
    spec=importlib.util.spec_from_file_location(name,HERE.parent/rel)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module
p4=load("_guard_stance","discourse-04/stance_discourse.py")
p5=load("_guard_causal","discourse-05/causal_discourse.py")
SUPPORTED={p4.PROFILE:p4,p5.PROFILE:p5}
MAX_TRANSCRIPT=p4.MAX_TRANSCRIPT
def require(v):
    if not v:raise ValueError("invalid or incompatible dependency guard input")
def decode(raw):
    try:
        require(isinstance(raw,str)and len(raw.encode("utf-8"))<=MAX_TRANSCRIPT)
        h=p4.lex.tree_of(raw.split("\n",1)[0]);require(isinstance(h,list)and len(h)>=2 and h[0]=="hello"and isinstance(h[1],str)and h[1]in SUPPORTED)
        p=SUPPORTED[h[1]]
        return p.decode_transcript(raw),p.inspect_transcript(raw)
    except(TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("invalid dependency guard transcript")from e
def evaluate(raw):
    d,s=decode(raw);answers={};deps={};live={}
    for r in d["records"]:
        k=r["type"]
        if k=="answer":answers[r["question"]]=r["claim"]
        elif k=="depend":deps[r["id"]]=r
        elif k=="conflict"and s["conflict_states"][r["id"]]=="live":
            for claim in (r["left"],r["right"]):live.setdefault(claim,[]).append(r["id"])
    raw_states=dict(s["dependency_states"]);require(set(raw_states)==set(deps))
    decisions={}
    for i,r in deps.items():
        state=raw_states[i];require(state in("met","unmet","unknown"))
        support=answers.get(r["prerequisite"])if r["condition"]=="resolved"else r["prerequisite"]
        conflicts=sorted(live.get(support,[]))
        guarded="blocked_live_conflict"if state=="met"and conflicts else state
        decisions[i]=dict(raw_state=state,supporting_claim=support,live_conflict_ids=conflicts,guarded_state=guarded,policy_satisfied=guarded=="met")
    return dict(profile=PROFILE,discourse_profile=d["profile"],context=d["context"],canonical_wire_sha256=hashlib.sha256(raw.encode("utf-8")).hexdigest(),raw_dependency_states=raw_states,decisions=decisions,authorization_established=False)
