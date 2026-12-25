"""Public development example (not a blinded test). No network."""
import json
from coord_v02 import Session, encode, validate_exchange, tree_of, decode_message

S=Session("sample",("a","b"))
Q=dict(context="sample",message="m1",act="q1",speaker="a",recipient="b",op="request",
       target="One public AXIOM or LibraryOfAlexandriAI test run",
       constraints=["Return exact observed test counts, source URL/commit and unresolved limitations","read-only"])
R=dict(context="sample",message="m2",act="r1",speaker="b",recipient="a",op="reply",reply_to="q1",status="complete",
       counts=[dict(label="local",passed=82,total=82),dict(label="ci-workflows",passed=2,total=2)],
       artifacts=[dict(role="tested-head",algorithm="git-sha1",digest="9884532bb2abf8942f1086868ea4b81dad00da66"),
                  dict(role="merged",algorithm="git-sha1",digest="27ed47d1c1fd9e761eb13450ca117a4c4200961d")],
       sources=["https://github.com/e-gnatakis/AXIOM/actions/runs/51777357327","https://github.com/e-gnatakis/AXIOM/actions/runs/51777357358"],
       limitations=["CLI checks preserved bytes and report consistency; raw strain/Q-map arrays and scientific truth not established."],
       blockers=[])

def compact_json(x): return json.dumps(x,separators=(",",":"),ensure_ascii=False)

def json_positional(m):
    # Same positional schema as SX, but actual decoded values (not escaped text atoms).
    common=[m["context"],m["message"],m["act"],m["speaker"],m["recipient"]]
    if m["op"]=="request":return ["q",*common,"inspect",m["target"],["constraints",*m["constraints"]]]
    return ["r",*common,m["reply_to"],m["status"],
            ["counts",*[["n",c["label"],c["passed"],c["total"]] for c in m["counts"]]],
            ["artifacts",*[["a",a["role"],a["algorithm"],a["digest"]] for a in m["artifacts"]]],
            ["sources",*m["sources"]],["limitations",*m["limitations"]],["blockers",*m["blockers"]]]

def english(m):
    head=f'Context {m["context"]}, message {m["message"]}, act {m["act"]}: {m["speaker"]} to {m["recipient"]}. '
    if m["op"]=="request":return head+f'Inspect {m["target"]}. Constraints: {", ".join(m["constraints"])}'
    return head+f'Reply to {m["reply_to"]}, {m["status"]}. Counts: '+", ".join(f'{c["label"]} {c["passed"]}/{c["total"]}' for c in m["counts"])+". Artifacts: "+", ".join(f'{a["role"]} {a["algorithm"]} {a["digest"]}' for a in m["artifacts"])+". Sources: "+"; ".join(m["sources"])+". Limitations: "+"; ".join(m["limitations"])+". Blockers: "+("; ".join(m["blockers"]) or "none")+"."

def measure(session, messages):
    wires=[encode(m,session) for m in messages]
    assert validate_exchange(session,wires)==messages
    d={
      "coord_sx":(session.hello(),wires),
      "json_positional":(compact_json(["hello","NOEMA-COORD/0.2",session.context,*session.participants]),[compact_json(json_positional(m)) for m in messages]),
      "json_objects":(compact_json(dict(profile="NOEMA-COORD/0.2",context=session.context,participants=session.participants)),[compact_json(m) for m in messages]),
      "english":(f"Profile NOEMA-COORD/0.2; context {session.context}; participants "+", ".join(session.participants)+".",[english(m) for m in messages]),
    }
    out={}
    for name,(hello,frames) in d.items():
        out[name]={"negotiation_bytes":len(hello.encode()),"warm_bytes":len("\n".join(frames).encode()),
                   "cold_bytes":len("\n".join([hello,*frames]).encode()),"frame_bytes":[len(f.encode()) for f in frames]}
    return out

if __name__=="__main__":
    print(json.dumps(measure(S,[Q,R]),indent=2))
