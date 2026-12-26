"""Evaluate optional dependency guard policy; never opens source URLs."""
import argparse,json,sys
from guard import evaluate,MAX_TRANSCRIPT
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=("check",));p.parse_args()
    try:
        b=sys.stdin.buffer.read(MAX_TRANSCRIPT+2)
        if len(b)>MAX_TRANSCRIPT+1:raise ValueError("input size")
        s=b.decode("utf-8")
        if s.endswith("\n"):s=s[:-1]
        print(json.dumps(evaluate(s),ensure_ascii=True,indent=2));return 0
    except(ValueError,TypeError,UnicodeError,RecursionError,OverflowError):
        print("Invalid or incompatible dependency guard input",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
