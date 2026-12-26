"""Check actual finite graph carrier and export projected canonical records/trace."""
import argparse,json,sys
import graph_carrier as g
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=("check","project"));a=p.parse_args()
    try:
        raw=sys.stdin.buffer.read(g.cp.LIMIT+1)
        if a.command=="check":
            report=g.check_graph(raw);print(json.dumps(report,ensure_ascii=True,indent=2));return 0 if report["accepted"]else 2
        report=g.projection_bundle(raw);print(json.dumps(report,ensure_ascii=True,indent=2));return 0 if report["canonical"]["accepted"]else 2
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError,RuntimeError,OSError):
        print("Invalid or incompatible B11 graph carrier",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
