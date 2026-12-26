"""Combine independent written-grammar expectations and explicit boundary cases before implementation."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
SPEC_COMMIT="f657c3fc6bf03762049cd65aa14ba20adb782415"
H="(hello NOEMA-DISCOURSE/0.2 demo a b)"
S="(scope s1 b sample fictional)"
E="(source e1 b https://example.org/study)"
M="quantity-metric";SUB="subject";UNIT="g"
def r(n,d):return {"numerator":str(n),"denominator":str(d)}
def state():return {"claim_states":{"c1":"active"},"successors":{},"conflict_states":{},"open_states":{},"dependency_states":{},"authorization_established":False}
def boundary_cases():
    out=[]
    def add(name,n,d,unc,valid=True,expected=None,unit=UNIT):
        suffix=" "+unc if unc else ""
        wire=f"{H}\n{S}\n{E}\n(claim c1 b ExternalLab reported s1 certain (quantity {M} {SUB} (rational {n} {d}) {unit}{suffix}) (evidence e1))"
        if valid:
            expected=expected or {"kind":"not-stated"}
            q={"kind":"quantity","metric":M,"subject":SUB,"value":r(n,d),"unit":unit,"uncertainty":expected}
            exp={"quantity_statements":{"c1":q},**state()}
        else:exp=None
        out.append(dict(name=name,valid=valid,transcript=wire,expect=exp,author="boundary-generator"))
    add("max-exact-positive",999999999999999999,999999999999999998,"(uncertainty not-stated)")
    add("max-exact-negative",-999999999999999999,1,"(uncertainty unknown)",expected={"kind":"unknown"})
    add("exact-zero",0,1,"(uncertainty not-stated)")
    add("zero-unreduced",0,2,"(uncertainty not-stated)",False)
    add("negative-zero","-0",1,"(uncertainty not-stated)",False)
    add("positive-sign","+1",2,"(uncertainty not-stated)",False)
    add("leading-zero","01",2,"(uncertainty not-stated)",False)
    add("denominator-leading-zero",1,"02","(uncertainty not-stated)",False)
    add("fraction-unreduced",-2,4,"(uncertainty unknown)",False)
    add("zero-denominator",1,0,"(uncertainty not-stated)",False)
    add("negative-denominator",1,-2,"(uncertainty not-stated)",False)
    add("too-large-numerator",1000000000000000000,1,"(uncertainty not-stated)",False)
    add("too-large-denominator",1,1000000000000000000,"(uncertainty not-stated)",False)
    add("negative-range",-1,3,"(uncertainty containing-range (rational -1 2) (rational 0 1))",expected={"kind":"containing-range","lower":r(-1,2),"upper":r(0,1)})
    add("degenerate-range",1,3,"(uncertainty containing-range (rational 1 3) (rational 1 3))",expected={"kind":"containing-range","lower":r(1,3),"upper":r(1,3)})
    add("reversed-range",0,1,"(uncertainty containing-range (rational 1 1) (rational -1 1))",False)
    add("range-bound-unreduced",0,1,"(uncertainty containing-range (rational -2 4) (rational 1 1))",False)
    add("exact-range-binary64-trap",999999999999999998,999999999999999999,"(uncertainty containing-range (rational 1 1) (rational 2 1))",False)
    add("exact-range-near-one",999999999999999998,999999999999999999,"(uncertainty containing-range (rational 999999999999999997 999999999999999998) (rational 1 1))",expected={"kind":"containing-range","lower":r(999999999999999997,999999999999999998),"upper":r(1,1)})
    add("unknown-uncertainty-mark",1,2,"(uncertainty zero)",False)
    add("quantity-no-uncertainty",1,2,"",False)
    add("quantity-unit-unnecessary-quote",1,2,"(uncertainty not-stated)",False,unit='"g"')
    return out
def freeze():
    independent=json.loads((HERE/"grammar-author-cases.json").read_text())
    cases=[dict(x,author="grammar-only-independent")for x in independent]+boundary_cases()
    assert len({x["name"]for x in cases})==len(cases)
    return dict(profile="NOEMA-QUANTITY-CONFORMANCE-FREEZE/0.1",spec_commit=SPEC_COMMIT,
      spec_sha256=hashlib.sha256((HERE/"SPECIFICATION.md").read_bytes()).hexdigest(),
      method="Independent written grammar author labels/state and explicit boundary expectations before any implementation. All fictional except explicitly reported exact pinned Palmer source case. Legacy corpus frozen separately under discourse-01; no quantity code used.",cases=cases)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
