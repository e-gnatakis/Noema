"""Check actual finite DRT-like carrier and export canonical projection/trace."""
import argparse,json,sys
import drt_carrier as d
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=("check","project"));a=p.parse_args()
    try:
        raw=sys.stdin.buffer.read(d.cp.LIMIT+1)
        if a.command=="check":
            r=d.check_drt(raw);print(json.dumps(r,ensure_ascii=True,indent=2));return 0 if r["accepted"]else 2
        r=d.projection_bundle(raw);print(json.dumps(r,ensure_ascii=True,indent=2));return 0 if r["canonical"]["accepted"]else 2
    except(ValueError,TypeError,KeyError,UnicodeError,RecursionError,RuntimeError,OSError):
        print("Invalid or incompatible B11 DRT carrier",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
