"""Local version-specific causal discourse CLI; never opens source URLs."""
import argparse,json,sys
from causal_discourse import decode_transcript,inspect_transcript,encode_transcript,project_previous,project_event,project_quantity,project_legacy,MAX_TRANSCRIPT
def pairs(items):
    o={}
    for k,v in items:
        if k in o:raise ValueError("duplicate JSON field")
        o[k]=v
    return o
def constant(_):raise ValueError("nonfinite JSON value")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=("decode","check","both","encode","project04","project03","project02","project01"));a=p.parse_args()
    try:
        limit=MAX_TRANSCRIPT*6+65536 if a.command=="encode"else MAX_TRANSCRIPT+1
        raw=sys.stdin.buffer.read(limit+1)
        if len(raw)>limit:raise ValueError("input size")
        s=raw.decode("utf-8")
        if a.command=="encode":
            print(encode_transcript(json.loads(s,object_pairs_hook=pairs,parse_constant=constant)));return 0
        if s.endswith("\n"):s=s[:-1]
        if a.command=="project04":print(project_previous(s));return 0
        if a.command=="project03":print(project_event(s));return 0
        if a.command=="project02":print(project_quantity(s));return 0
        if a.command=="project01":print(project_legacy(s));return 0
        n=decode_transcript(s);state=inspect_transcript(s)
        result=n if a.command=="decode"else state if a.command=="check"else {"normalized":n,"state":state}
        print(json.dumps(result,ensure_ascii=True,indent=2));return 0
    except (ValueError,TypeError,UnicodeError,RecursionError,OverflowError):
        print("Invalid or incompatible causal discourse",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
