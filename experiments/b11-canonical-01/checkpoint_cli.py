"""CLI for the finite B11 canonical checkpoint, no carrier or network access."""
import argparse,json,sys
from checkpoint import check,canonicalize,LIMIT
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=("check","canonicalize"));a=p.parse_args()
    try:
        raw=sys.stdin.buffer.read(LIMIT+1)
        if a.command=="canonicalize":sys.stdout.write(canonicalize(raw));return 0
        result=check(raw);print(json.dumps(result,ensure_ascii=True,indent=2));return 0 if result["accepted"]else 2
    except (OSError,RuntimeError,ValueError,TypeError,UnicodeError,RecursionError):
        print("Invalid or incompatible B11 canonical checkpoint",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
