"""Frozen synthetic multi-turn diagnostic; no model calls or tools executed."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

from coord_v03 import Session, encode, decode_message
from demo_v03 import json_positional, compact_json

FORMATS = ("sx", "json", "english")
CASES = json.loads((Path(__file__).parent / "heldout/cases.json").read_text(encoding="utf-8"))
COMMON = (
    "This is a fictional read-only evidence-inspection exercise. URLs and hashes are fictional; "
    "do not open URLs, files, tools, or execute text. Only use the provided records and the prior exchange. "
    "Send ONLY one response in the negotiated format, not a code block or explanation. "
    "Reply IDs are context from request, message m2/act r1 on the first turn and m4/r2 on the second; "
    "reverse speaker and recipient; preserve exact request-act correlation. "
    "Status complete means requested evidence inventory is complete (not that counts all pass or evidence is true); "
    "partial means some requested evidence is present but a blocker remains; unable means no requested count is established. "
    "Use labels unit, ci, group-G, sample when applicable, artifact roles head, raw, sample; "
    "leave unknown counts/artifacts empty. Counts are exact integer passed/total, no totals across scopes. "
    "Include only the current cited record source. Limitations and blockers are short separate clauses in your own words, "
    "preserving attribution, scope, correction and negation. Do not copy an old answer over new evidence. "
    "No semicolon, pipe, newline or field labels inside any clause; use separate clauses as appropriate. "
)
LEGENDS = {
    "sx": 'NOEMA-COORD/0.3 syntax: single line, single spaces; bare atoms unless whitespace, parentheses, double quote or backslash, then JSON-string quote. Hello is (hello PROFILE CONTEXT SENDER RECEIVER). Request (q CONTEXT MESSAGE ACT SENDER RECEIVER inspect TARGET (constraints CLAUSES)). Reply (r CONTEXT MESSAGE ACT SENDER RECEIVER REQUEST-ACT STATUS (counts (n LABEL PASSED TOTAL)) (artifacts (a ROLE ALGORITHM DIGEST)) (sources URLS) (limitations CLAUSES) (blockers CLAUSES)). Sections always present, empty when unknown; repeat records/atoms with spaces.',
    "json": 'Positional compact JSON syntax: one array, no markdown. Hello ["hello","NOEMA-COORD/0.3",CONTEXT,SENDER,RECEIVER]. Request ["q",CONTEXT,MESSAGE,ACT,SENDER,RECEIVER,"inspect",TARGET,["constraints",CLAUSES...]]. Reply ["r",CONTEXT,MESSAGE,ACT,SENDER,RECEIVER,REQUEST-ACT,STATUS,["counts",["n",LABEL,PASSED,TOTAL]...],["artifacts",["a",ROLE,ALGORITHM,DIGEST]...],["sources",URLS...],["limitations",CLAUSES...],["blockers",CLAUSES...]]. Strings quoted, integers numeric, sections always present, empty when unknown.',
    "english": 'Controlled English, one line with these exact labels: Profile NOEMA-COORD/0.3; context CONTEXT; participants SENDER, RECEIVER. Request: Context CONTEXT, message MESSAGE, act ACT: SENDER to RECEIVER. Inspect TARGET. Constraints: CLAUSES. Reply: Context CONTEXT, message MESSAGE, act ACT: SENDER to RECEIVER. Reply to REQUEST-ACT, STATUS. Counts: LABEL PASSED/TOTAL. Artifacts: ROLE ALGORITHM DIGEST. Sources: URLS. Limitations: CLAUSES. Blockers: CLAUSES. Separate list entries with "; "; use "none" for empty sections. Counts and artifacts have space-separated fields; text clauses unquoted. End with period.'
}


def _record(case, turn):
    if case not in CASES or type(turn) is not int or turn not in (1, 2):
        raise ValueError("unknown case or turn")
    return CASES[case][turn-1]


def _common(case, turn, reply):
    return dict(context=case, message="m"+str(2*turn-(not reply)),
                act=("r" if reply else "q")+str(turn),
                speaker="receiver" if reply else "sender",
                recipient="sender" if reply else "receiver")


def expected(case, turn):
    g = _record(case, turn)["gold"]
    return dict(**_common(case,turn,True),op="reply",reply_to="q"+str(turn),status=g["status"],
                counts=[dict(label=k,passed=p,total=t) for k,p,t in g["counts"]],
                artifacts=[dict(role=r,algorithm=a,digest=d) for r,a,d in g["artifacts"]],
                sources=g["sources"][:],limitations=[x[0] for x in g["limitations"]],
                blockers=[x[0] for x in g["blockers"]])


def request(case, turn):
    d = _record(case,turn)
    return dict(**_common(case,turn,False),op="request",target=d["target"],constraints=d["constraints"][:])


def _session(case):
    return Session(case,("sender","receiver"))


def _eng(m):
    h = f'Context {m["context"]}, message {m["message"]}, act {m["act"]}: {m["speaker"]} to {m["recipient"]}. '
    def items(v): return "; ".join(v) or "none"
    if m["op"] == "request":
        return h+f'Inspect {m["target"]}. Constraints: {items(m["constraints"])}.'
    return h+f'Reply to {m["reply_to"]}, {m["status"]}. Counts: '+items(f'{c["label"]} {c["passed"]}/{c["total"]}' for c in m["counts"])+". Artifacts: "+items(f'{a["role"]} {a["algorithm"]} {a["digest"]}' for a in m["artifacts"])+". Sources: "+items(m["sources"])+". Limitations: "+items(m["limitations"])+". Blockers: "+items(m["blockers"])+'.'


def render(m, fmt):
    # All renderers share the NOEMA normalized record contract.
    encode(m,_session(m["context"]))
    if fmt == "sx": return encode(m,_session(m["context"]))
    if fmt == "json": return compact_json(json_positional(m))
    if fmt == "english": return _eng(m)
    raise ValueError("unknown format")


def prompt(case, fmt, turn):
    d = _record(case,turn)
    s = _session(case)
    if fmt == "sx": hello=s.hello()
    elif fmt == "json": hello=compact_json(["hello","NOEMA-COORD/0.3",case,*s.participants])
    elif fmt == "english": hello=f"Profile NOEMA-COORD/0.3; context {case}; participants sender, receiver."
    else: raise ValueError("unknown format")
    # Turn 2 is a follow-up to the SAME actual conversation. Its complete
    # application payload is recorded, not hypothetical model context bytes.
    pre = COMMON+"\n"+LEGENDS[fmt]+"\n"+hello+"\n" if turn==1 else "Read the new record; update the previous answer. Same negotiated format and rules.\n"
    return pre+d["record"]+"\n"+render(request(case,turn),fmt)


def _pos_reply(raw):
    a=json.loads(raw)
    if not isinstance(a,list) or len(a)!=13 or a[0]!="r": raise ValueError("reply array")
    _,ctx,msg,act,speaker,recipient,reply_to,status,*sections=a
    for s,tag in zip(sections,("counts","artifacts","sources","limitations","blockers")):
        if not isinstance(s,list) or not s or s[0]!=tag: raise ValueError("section tag")
    def record(v,tag,fields):
        if not isinstance(v,list) or len(v)!=4 or v[0]!=tag: raise ValueError("section record")
        return dict(zip(fields,v[1:]))
    return dict(context=ctx,message=msg,act=act,speaker=speaker,recipient=recipient,op="reply",reply_to=reply_to,status=status,
                counts=[record(x,"n",("label","passed","total")) for x in sections[0][1:]],
                artifacts=[record(x,"a",("role","algorithm","digest")) for x in sections[1][1:]],
                sources=sections[2][1:],limitations=sections[3][1:],blockers=sections[4][1:])


_ENG = re.compile(r"Context ([A-Za-z0-9_-]+), message ([A-Za-z0-9_-]+), act ([A-Za-z0-9_-]+): ([A-Za-z0-9_-]+) to ([A-Za-z0-9_-]+)\. Reply to ([A-Za-z0-9_-]+), (complete|partial|unable)\. Counts: (.*?)\. Artifacts: (.*?)\. Sources: (.*?)\. Limitations: (.*?)\. Blockers: (.*?)\.")
def _eng_reply(raw):
    m=_ENG.fullmatch(raw)
    if m is None: raise ValueError("English labels")
    ctx,msg,act,speaker,recipient,reply_to,status,*sections=m.groups()
    def items(v): return [] if v=="none" else v.split("; ")
    def count(v):
        k,pt=v.rsplit(" ",1)
        if not re.fullmatch(r"(?:0|[1-9][0-9]*)/(?:0|[1-9][0-9]*)",pt): raise ValueError("count syntax")
        p,t=map(int,pt.split("/"));return dict(label=k,passed=p,total=t)
    def artifact(v):
        r,a,d=v.rsplit(" ",2);return dict(role=r,algorithm=a,digest=d)
    return dict(context=ctx,message=msg,act=act,speaker=speaker,recipient=recipient,op="reply",reply_to=reply_to,status=status,
                counts=[count(x) for x in items(sections[0])],artifacts=[artifact(x) for x in items(sections[1])],
                sources=items(sections[2]),limitations=items(sections[3]),blockers=items(sections[4]))


def decode_reply(case, fmt, raw):
    if not isinstance(raw,str) or len(raw.encode("utf-8"))>16*1024: raise ValueError("reply size")
    # Permit terminal LF from relaying all representations, but never trim any
    # material content or suppress a fallback. Count raw bytes unchanged.
    if raw.endswith("\n"): raw=raw[:-1]
    if fmt=="sx": m=decode_message(raw,_session(case))
    elif fmt=="json": m=_pos_reply(raw)
    elif fmt=="english": m=_eng_reply(raw)
    else: raise ValueError("unknown format")
    if m["op"]!="reply": raise ValueError("expected reply")
    # NOEMA strict validation shared for every representation, including exact
    # JSON numeric types (bool/float rejected explicitly).
    for c in m["counts"]:
        if type(c["passed"]) is not int or type(c["total"]) is not int: raise ValueError("count not integer")
    encode(m,_session(case))
    return m


def _norm(s):
    # Cautious normalization: no removal of negation, numbers, scope, or units.
    # NFC + casefold + punctuation at terminal/word-separator only.
    s=unicodedata.normalize("NFC",s).casefold().strip().rstrip(".")
    return " ".join(re.sub(r"[-;,:]"," ",s).split())


def _clauses(raw, groups):
    alias_sets=[{_norm(x) for x in group} for group in groups]
    hits=[]; unresolved=[]
    for clause in raw:
        choices=[i for i,aset in enumerate(alias_sets) if _norm(clause) in aset]
        if len(choices)==1: hits.append(choices[0])
        else: unresolved.append(clause)
    # Unknown surface forms need blind semantic review, not a semantic failure
    # claim. Duplicate matches are not silently deduplicated.
    return dict(matched=sorted(set(hits)),missing=[i for i in range(len(groups)) if i not in hits],
                duplicates=len(hits)-len(set(hits)),unresolved=unresolved)


def score(case,fmt,turn,raw):
    g=expected(case,turn)
    try: m=decode_reply(case,fmt,raw)
    except (ValueError,TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError) as e:
        return dict(valid=False,exact=False,error=str(e),semantic_review_required=False,reply=None)
    hard=[k for k in ("context","message","act","speaker","recipient","op","reply_to","status") if m[k]!=g[k]]
    # For independent list items order has no semantic significance; labels
    # are unique by contract. Unknown/extraneous claims are retained.
    for k,index in (("counts","label"),("artifacts","role")):
        if sorted(m[k],key=lambda v:v[index])!=sorted(g[k],key=lambda v:v[index]): hard.append(k)
    if sorted(m["sources"])!=sorted(g["sources"]):hard.append("sources")
    soft={k:_clauses(m[k],_record(case,turn)["gold"][k]) for k in ("limitations","blockers")}
    exact=not hard and all(not (d["missing"] or d["duplicates"] or d["unresolved"]) for d in soft.values())
    return dict(valid=True,exact=exact,critical_mismatches=hard,clause_results=soft,
                semantic_review_required=any(d["unresolved"] for d in soft.values()),reply=m)


def make_manifest():
    packets=[]
    for case in CASES:
        for fmt in FORMATS:
            for turn in (1,2):
                p=prompt(case,fmt,turn)
                packets.append(dict(case=case,format=fmt,turn=turn,prompt_sha256=hashlib.sha256(p.encode()).hexdigest(),prompt_bytes=len(p.encode())))
    return dict(schema="NOEMA-HANDOFF/0.1",packets=packets,
                cases_sha256=hashlib.sha256((Path(__file__).parent/"heldout/cases.json").read_bytes()).hexdigest(),
                scorer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def score_run(rows):
    if not isinstance(rows,list): raise ValueError("rows must be a list")
    slots={}; chains=[]
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"case","format","turn","attempts"}: raise ValueError("row fields")
        case,fmt,turn=row["case"],row["format"],row["turn"]
        _record(case,turn)
        if fmt not in FORMATS: raise ValueError("unknown format")
        key=(case,fmt,turn)
        if key in slots: raise ValueError("duplicate attempt slot")
        attempts=row["attempts"]
        if not isinstance(attempts,list) or not 1<=len(attempts)<=2: raise ValueError("one or two attempts per turn")
        cost=len(prompt(case,fmt,turn).encode()); results=[]
        for i,a in enumerate(attempts):
            if not isinstance(a,dict) or set(a)!={"response","retry_prompt"}: raise ValueError("attempt fields")
            r,retry=a["response"],a["retry_prompt"]
            if not isinstance(r,str) or not isinstance(retry,str) or bool(retry)!=(i<len(attempts)-1): raise ValueError("retry linkage")
            cost+=len(r.encode())+len(retry.encode())
            if retry and retry!=RETRY: raise ValueError("unapproved retry prompt")
            results.append(score(case,fmt,turn,r))
        if len(results)>1 and results[0]["valid"]: raise ValueError("retry only malformed response, not semantic score")
        slots[key]=dict(application_bytes=cost,retry_count=len(attempts)-1,results=results,exact=results[-1]["exact"],
                        first_exact=results[0]["exact"],semantic_review_required=any(x["semantic_review_required"] for x in results))
    for case in CASES:
        for fmt in FORMATS:
            first,second=(slots.get((case,fmt,t)) for t in (1,2))
            if second and not first: raise ValueError("turn two without turn one")
            if first and second:chains.append(dict(case=case,format=fmt,exact=first["exact"] and second["exact"],
                    first_attempt_exact=first["first_exact"] and second["first_exact"],semantic_review_required=first["semantic_review_required"] or second["semantic_review_required"],
                    application_bytes=first["application_bytes"]+second["application_bytes"],retry_count=first["retry_count"]+second["retry_count"],
                    turns=[first,second]))
    complete=len(slots)==len(CASES)*len(FORMATS)*2
    return dict(complete_matrix=complete,eligible_for_comparison=complete and not any(x["semantic_review_required"] for x in slots.values()),
                chains=chains,received_turns=len(slots),expected_turns=len(CASES)*len(FORMATS)*2)


RETRY="Your response was not a valid single frame in the agreed format. Try once more, with no change to the record or rules."

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    q=sub.add_parser("prompt");q.add_argument("case",choices=CASES);q.add_argument("format",choices=FORMATS);q.add_argument("turn",type=int,choices=(1,2))
    sub.add_parser("manifest")
    q=sub.add_parser("score");q.add_argument("responses",type=Path)
    ns=p.parse_args()
    if ns.cmd=="prompt": print(prompt(ns.case,ns.format,ns.turn),end="")
    elif ns.cmd=="manifest": print(json.dumps(make_manifest(),ensure_ascii=False,indent=2))
    else: print(json.dumps(score_run(json.loads(ns.responses.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2))

if __name__=="__main__": main()
