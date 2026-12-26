"""Check actual finite recursive AST carrier and output projection/trace."""
import argparse,json,sys
import ast_carrier as a
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=("check","project"));v=p.parse_args()
    try:
        raw=sys.stdin.buffer.read(a.cp.LIMIT+1)
        if v.command=="check":
            r=a.check_ast(raw);print(json.dumps(r,ensure_ascii=True,indent=2));return 0 if r["accepted"]else 2
        r=a.projection_bundle(raw);print(json.dumps(r,ensure_ascii=True,indent=2));return 0 if r["canonical"]["accepted"]else 2
    except(ValueError,TypeError,KeyError,UnicodeError,RecursionError,RuntimeError,OSError):
        print("Invalid or incompatible B11 AST carrier",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
