"""Corrected setup diagnostic, separate immutable v0.2; same wire codec."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).parent
# Isolated namespace prevents mutating v0.1 frozen rubric/state in either tests
# or an analysis process that also inspects the earlier failure.
_spec=importlib.util.spec_from_file_location("_noema_handoff_v02_base",HERE/"handoff_benchmark.py")
_base=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)
CASES=json.loads((HERE/"heldout-v02/cases.json").read_text(encoding="utf-8"))
_base.CASES=CASES
_base.COMMON=(_base.COMMON+
    "Artifact algorithm literals: git-sha1 for exactly 40 lowercase hex digits, sha256 for exactly 64 lowercase hex digits. "
    "Do not repeat the hello or Profile line; no Reply: heading. Output only the reply beginning with its Context or native reply marker. "
    "For dependency checks use label dependency. Use concise separate limitation clauses only for the requested limitations; "
    "a count or reported fact already in its dedicated field need not be repeated in limitations. ")
_base.LEGENDS=dict(_base.LEGENDS)
_base.LEGENDS["english"]=(
    'Controlled English, one line with these exact labels. Request begins Context CONTEXT, message MESSAGE, act ACT: SENDER to RECEIVER. Inspect TARGET. Constraints: CLAUSES. '
    'Your response starts exactly Context CONTEXT, message MESSAGE, act ACT: SENDER to RECEIVER. Reply to REQUEST-ACT, STATUS. Counts: LABEL PASSED/TOTAL. '
    'Artifacts: ROLE ALGORITHM DIGEST. Sources: URLS. Limitations: CLAUSES. Blockers: CLAUSES. '
    'Replace uppercase placeholders with values; do not prepend Profile or Reply:. Separate list items with "; "; use "none" for empty sections. '
    'Counts and artifacts have space-separated fields; text clauses unquoted. End with period.')
FORMATS=_base.FORMATS
prompt=_base.prompt
score=_base.score
expected=_base.expected
render=_base.render
score_run=_base.score_run
RETRY=_base.RETRY

def make_manifest():
    packets=[]
    for c in CASES:
        for f in FORMATS:
            for t in (1,2):
                p=prompt(c,f,t)
                packets.append(dict(case=c,format=f,turn=t,prompt_sha256=hashlib.sha256(p.encode()).hexdigest(),prompt_bytes=len(p.encode())))
    return dict(schema="NOEMA-HANDOFF/0.2",packets=packets,
                cases_sha256=hashlib.sha256((HERE/"heldout-v02/cases.json").read_bytes()).hexdigest(),
                scorer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                frozen_base_sha256=hashlib.sha256((HERE/"handoff_benchmark.py").read_bytes()).hexdigest())

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
    q=sub.add_parser("prompt");q.add_argument("case",choices=CASES);q.add_argument("format",choices=FORMATS);q.add_argument("turn",type=int,choices=(1,2))
    sub.add_parser("manifest")
    q=sub.add_parser("score");q.add_argument("responses",type=Path)
    ns=p.parse_args()
    if ns.cmd=="prompt":print(prompt(ns.case,ns.format,ns.turn),end="")
    elif ns.cmd=="manifest":print(json.dumps(make_manifest(),ensure_ascii=False,indent=2))
    else:print(json.dumps(score_run(json.loads(ns.responses.read_text(encoding="utf-8"))),ensure_ascii=False,indent=2))

if __name__=="__main__":main()
