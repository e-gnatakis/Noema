"""Experimental, inert NOEMA-COORD/0.3 candidate; no execution or authority."""
from dataclasses import dataclass
import re
import json
import ipaddress
from urllib.parse import urlsplit

VERSION = "NOEMA-COORD/0.3"
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
BARE = re.compile(r'[^\s()"\\]+')
AUTHORITY = re.compile(r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?::443)?")
MAX_BYTES = 16384

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def ident(value):
    require(isinstance(value, str) and ID.fullmatch(value), "invalid identifier")
    return value

def atom(value):
    require(isinstance(value, str) and 0 < len(value) <= 1024 and bool(value.strip()), "invalid text")
    require(not any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in value), "control characters or surrogate")
    return value if BARE.fullmatch(value) else json.dumps(value, ensure_ascii=False)

def atom_list(values):
    require(isinstance(values,list) and 1 <= len(values) <=16,"invalid constraint list")
    return [atom(v) for v in values]

def decode(value):
    require(isinstance(value, str), "expected atom")
    result = json.loads(value) if value.startswith('"') else value
    require(atom(result) == value, "noncanonical text atom")
    return result

def uint(value):
    require(isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]{0,8}", value), "invalid count")
    return int(value)

def url(value):
    require(isinstance(value,str) and value.startswith("https://"), "invalid HTTPS reference")
    require(not any(c.isspace() or c in "\\?#" or ord(c)<32 or ord(c)==127 for c in value), "invalid URL character")
    s=urlsplit(value)
    require(bool(AUTHORITY.fullmatch(s.netloc)) and len(s.netloc)<=257 and not s.username and not s.password, "invalid URL authority")
    host=s.hostname
    if all(c.isdigit() or c=="." for c in host):
        ipaddress.IPv4Address(host)
    require(not re.search(r"%(?![0-9A-Fa-f]{2})",s.path),"malformed URL percent escape")
    return value

def sexp(tree):
    return "(" + " ".join(sexp(x) if isinstance(x, list) else x for x in tree) + ")"

def tree_of(wire):
    require(isinstance(wire,str) and len(wire.encode("utf-8"))<=MAX_BYTES,"frame too large")
    # Retain exact lexemes: quoted text has JSON string escapes, bare atoms never contain quotes.
    tokens=[]; i=0
    while i<len(wire):
        c=wire[i]
        if c.isspace():
            i+=1; continue
        if c in "()":
            token=c; i+=1
        elif c=='"':
            start=i; i+=1
            while i<len(wire):
                if wire[i]=="\\":
                    i+=2; continue
                if wire[i]=='"':
                    i+=1; break
                i+=1
            require(i<=len(wire) and wire[i-1]=='"',"unterminated quoted atom")
            token=wire[start:i]
            require(isinstance(json.loads(token),str),"invalid quoted atom")
        else:
            match=BARE.match(wire,i)
            require(match is not None,"invalid bare atom")
            token=match.group(); i=match.end()
        tokens.append(token)
        require(len(tokens)<=2048,"too many tokens")
    idx=0
    def read(depth=0):
        nonlocal idx
        require(depth<=8 and idx<len(tokens),"nesting or end of frame")
        token=tokens[idx]; idx+=1
        require(token!=")","unexpected close")
        if token!="(": return token
        parts=[]
        while idx<len(tokens) and tokens[idx]!=")":
            parts.append(read(depth+1))
        require(idx<len(tokens),"unclosed frame"); idx+=1
        return parts
    tree=read()
    require(idx==len(tokens) and isinstance(tree,list) and sexp(tree)==wire,"noncanonical frame")
    return tree

@dataclass(frozen=True)
class Session:
    context: str
    participants: tuple
    def __post_init__(self):
        ident(self.context)
        require(isinstance(self.participants,tuple) and len(self.participants)==2,"two distinct participants required")
        for p in self.participants: ident(p)
        require(len(set(self.participants))==2,"two distinct participants required")
    def hello(self):
        return sexp(["hello",VERSION,self.context,*self.participants])
    @classmethod
    def from_hello(cls,wire):
        t=tree_of(wire)
        require(len(t)==5 and t[:2]==["hello",VERSION], "unsupported negotiation")
        return cls(t[2],tuple(t[3:]))

def _encode(message, session):
    """Encode normalized typed dict; strict canonical decoder validates generated wire."""
    m=message
    require(isinstance(m,dict),"invalid message")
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

def _decode_message(wire,session):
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

def _validate_exchange(session,wires):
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

def _normalized(call,*args):
    try:
        return call(*args)
    except (TypeError,KeyError,AttributeError,UnicodeError) as exc:
        raise ValueError("malformed input") from exc

def encode(message,session):
    return _normalized(_encode,message,session)

def decode_message(wire,session):
    return _normalized(_decode_message,wire,session)

def validate_exchange(session,wires):
    return _normalized(_validate_exchange,session,wires)
