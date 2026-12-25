"""Experimental, inert NOEMA-COORD/0.2 candidate; no execution or authority."""
from dataclasses import dataclass
import re
from urllib.parse import quote, unquote, urlsplit
from tools.noema_sx02_validate import parse

VERSION = "NOEMA-COORD/0.2"
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
SAFE = "-._~:/@"
MAX_BYTES = 16384

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def ident(value):
    require(isinstance(value, str) and ID.fullmatch(value), "invalid identifier")
    return value

def atom(value):
    require(isinstance(value, str) and 0 < len(value) <= 1024, "invalid text")
    require(not any(ord(c) < 32 or ord(c) == 127 for c in value), "control characters")
    return quote(value, safe=SAFE, encoding="utf-8", errors="strict")

def atom_list(values):
    require(isinstance(values,list) and 1 <= len(values) <=16,"invalid constraint list")
    return [atom(v) for v in values]

def decode(value):
    require(isinstance(value, str), "expected atom")
    result = unquote(value, encoding="utf-8", errors="strict")
    require(atom(result) == value, "noncanonical text atom")
    return result

def uint(value):
    require(isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]{0,8}", value), "invalid count")
    return int(value)

def url(value):
    s = urlsplit(value)
    require(s.scheme == "https" and bool(s.hostname) and s.username is None and s.password is None
            and not s.query and not s.fragment and s.port in (None, 443), "invalid public source URL")
    require(not any(c.isspace() or c in "\\\\" for c in value), "invalid URL character")
    return value

def sexp(tree):
    return "(" + " ".join(sexp(x) if isinstance(x, list) else x for x in tree) + ")"

def tree_of(wire):
    require(isinstance(wire,str) and len(wire.encode("utf-8")) <= MAX_BYTES, "frame too large")
    tree = parse(wire,max_source_chars=MAX_BYTES,max_tokens=2048,max_depth=8)
    require(isinstance(tree,list) and sexp(tree)==wire, "noncanonical frame")
    return tree

@dataclass(frozen=True)
class Session:
    context: str
    participants: tuple
    def __post_init__(self):
        ident(self.context)
        require(len(self.participants)==2 and len(set(self.participants))==2, "two distinct participants required")
        for p in self.participants: ident(p)
    def hello(self):
        return sexp(["hello",VERSION,self.context,*self.participants])
    @classmethod
    def from_hello(cls,wire):
        t=tree_of(wire)
        require(len(t)==5 and t[:2]==["hello",VERSION], "unsupported negotiation")
        return cls(t[2],tuple(t[3:]))

def encode(message, session):
    """Encode normalized typed dict; strict canonical decoder validates generated wire."""
    m=message
    common=[m["context"],m["message"],m["act"],m["speaker"],m["recipient"]]
    require(all(isinstance(x,str) for x in common),"invalid metadata")
    if m["op"]=="request":
        require(set(m)=={"context","message","act","speaker","recipient","op","target","constraints"}, "request fields")
        t=["q",*common,"inspect",atom(m["target"]),["constraints",*atom_list(m["constraints"])]]
    elif m["op"]=="reply":
        require(set(m)=={"context","message","act","speaker","recipient","op","reply_to","status","counts","artifacts","sources","limitations","blockers"}, "reply fields")
        t=["r",*common,m["reply_to"],m["status"],
           ["counts",*[["n",atom(c["label"]),str(c["passed"]),str(c["total"])] for c in m["counts"] if _keys(c,{"label","passed","total"})]],
           ["artifacts",*[["a",atom(a["role"]),a["algorithm"],a["digest"]] for a in m["artifacts"] if _keys(a,{"role","algorithm","digest"})]],
           ["sources",*[atom(url(s)) for s in m["sources"]]],
           ["limitations",*[atom(s) for s in m["limitations"]]],
           ["blockers",*[atom(s) for s in m["blockers"]]]]
    else: raise ValueError("unknown op")
    wire=sexp(t)
    require(decode_message(wire,session)==m,"input is not canonical normalized message")
    return wire

def _keys(x, keys):
    require(isinstance(x,dict) and set(x)==keys,"unexpected fields")
    return True

def decode_message(wire,session):
    t=tree_of(wire)
    require(len(t)>=6 and t[0] in ("q","r"),"unsupported message")
    _,ctx,msg,act,speaker,recipient,*rest=t
    for v in (ctx,msg,act,speaker,recipient): ident(v)
    require(ctx==session.context and {speaker,recipient}==set(session.participants),"wrong session/participants")
    common=dict(context=ctx,message=msg,act=act,speaker=speaker,recipient=recipient)
    if t[0]=="q":
        require(len(rest)==3 and rest[0]=="inspect","unsupported request")
        constraints=rest[2]
        require(isinstance(constraints,list) and 2 <= len(constraints) <=17 and constraints[0]=="constraints","invalid constraint list")
        return dict(**common,op="request",target=decode(rest[1]),constraints=[decode(x) for x in constraints[1:]])
    require(len(rest)==7,"wrong reply field count")
    reply_to,status,*sections=rest
    ident(reply_to)
    require(status in ("complete","partial","unable"),"unknown status")
    tags=["counts","artifacts","sources","limitations","blockers"]
    require(all(isinstance(s,list) and 1<=len(s)<=17 and s[0]==tag for s,tag in zip(sections,tags)),"wrong section")
    counts=[]
    for n in sections[0][1:]:
        require(isinstance(n,list) and len(n)==4 and n[0]=="n","malformed count")
        p,total=uint(n[2]),uint(n[3]); require(p<=total,"passed exceeds total")
        counts.append(dict(label=decode(n[1]),passed=p,total=total))
    require(len({c["label"] for c in counts})==len(counts),"duplicate count label")
    artifacts=[]
    for a in sections[1][1:]:
        require(isinstance(a,list) and len(a)==4 and a[0]=="a","malformed artifact")
        algorithm,digest=a[2:]
        require(isinstance(digest,str) and ((algorithm=="git-sha1" and re.fullmatch("[0-9a-f]{40}",digest)) or
                (algorithm=="sha256" and re.fullmatch("[0-9a-f]{64}",digest))),"invalid digest")
        artifacts.append(dict(role=decode(a[1]),algorithm=algorithm,digest=digest))
    require(len({a["role"] for a in artifacts})==len(artifacts),"duplicate artifact role")
    sources=[url(decode(s)) for s in sections[2][1:]]
    limits=[decode(s) for s in sections[3][1:]]
    blockers=[decode(s) for s in sections[4][1:]]
    require(len(set(sources))==len(sources),"duplicate source")
    require(status!="complete" or (bool(counts) and bool(sources) and not blockers),"complete requires counts/sources and no blockers")
    require(status=="complete" or bool(blockers),"noncomplete requires blocker")
    return dict(**common,op="reply",reply_to=reply_to,status=status,counts=counts,artifacts=artifacts,sources=sources,limitations=limits,blockers=blockers)

def validate_exchange(session,wires):
    """Bounded ordered transcript; no replay, wrong-party reply, or implicit closure."""
    require(1<=len(wires)<=128,"transcript size")
    acts={}; ids=set(); resolved=set(); outputs=[]
    for wire in wires:
        m=decode_message(wire,session)
        require(m["message"] not in ids and m["act"] not in acts,"duplicate message/act")
        if m["op"]=="reply":
            prior=acts.get(m["reply_to"])
            require(prior is not None and prior["op"]=="request" and prior["speaker"]==m["recipient"] and prior["recipient"]==m["speaker"],"unmatched reply")
            require(m["reply_to"] not in resolved,"request already replied")
            resolved.add(m["reply_to"])
        acts[m["act"]]=m;ids.add(m["message"]);outputs.append(m)
    return outputs
