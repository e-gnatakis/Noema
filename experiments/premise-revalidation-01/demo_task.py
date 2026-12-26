"""Compose the actual transition task from two exact, small local fixtures."""
import json
from pathlib import Path
import sys
import premise_revalidation as p

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[0] / "source-literal-guard-01" / "atg116-task.json"
FIXTURE_PIN = "4496034f5d0250b0b990a9dfa3a930edf0c18cc3e464c6f6a53aba1745fee4bc"


def compose(fixture_raw, base_raw):
    if p.g.digest(fixture_raw) != FIXTURE_PIN:
        raise ValueError("frozen transition fixture changed")
    f = p.g.strict_load(fixture_raw)
    p.g.closed(f, ("prior", "proposal", "contract", "literal_task_base_sha256", "additional_checks"))
    if p.g.digest(base_raw) != f["literal_task_base_sha256"]:
        raise ValueError("original literal task changed")
    task = p.g.strict_load(base_raw)
    for a in f["additional_checks"]:
        matches = [b for b in task["literal_contract"]["bindings"]
                   if b["claim_role"] == a["claim_role"] and b["source_role"] == a["source_role"]]
        if len(matches) != 1:
            raise ValueError("ambiguous fixture binding")
        matches[0]["checks"].append(a["check"])
    if p.g.canonical_digest(task) != f["contract"]["literal_task_sha256"]:
        raise ValueError("derived literal task pin mismatch")
    return {"prior": f["prior"], "proposal": f["proposal"], "contract": f["contract"],
            "literal_task": task}


def load_task():
    return compose((HERE / "atg93-transition.json").read_bytes(), BASE.read_bytes())


if __name__ == "__main__":
    print(json.dumps(load_task(), ensure_ascii=False, separators=(",", ":")))
