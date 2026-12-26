# Typed recorded CNF report contract (experimental)

A report that says a proof was accepted is not the proof. A report that says an attempted proof is inconclusive is not a refutation. This optional contract checks the **recorded report's identity, types, declared source pins and internally consistent outcome**, not the underlying mathematics or authority.

The [Real008 experiment](../row-schema-01/real-reuse-008.md) exposed a repeated missing identity in English-derived answers. Native and named-field JSON both had exact answers; JSON required fewer application bytes. This contract makes the required identity and typed report fields explicit and checks them by the **same deterministic rules** regardless of carrier. It does not repair incomplete language or claim unique NOEMA superiority.

## Try it locally

The frozen independent fixture includes three public AXIOM checker reports (accepted proof, rejected UNSAT assertion via a satisfying assignment, inconclusive attempted proof) and two explicitly authored, equally bound carriers. No private trial transcript or model service is required.

From the repository root:

```sh
python - <<'PY'
import json
from pathlib import Path
base = json.loads(Path("experiments/cnf-report-contract-01/author-cases.json").read_text())["base"]
out = Path("/tmp/noema-cnf-contract")
out.mkdir(exist_ok=True)
for k in ("manifest", "prior", "schema", "wire", "reports", "answer", "bound_json"):
    (out / k).write_text(base[k], encoding="utf-8")
for k, raw in base["raw_reports"].items():
    (out / (k + ".json")).write_text(raw, encoding="utf-8")
PY
python experiments/cnf-report-contract-01/report_cli.py native \
  --manifest-file /tmp/noema-cnf-contract/manifest \
  --prior-file /tmp/noema-cnf-contract/prior --schema-file /tmp/noema-cnf-contract/schema \
  < /tmp/noema-cnf-contract/wire > /tmp/noema-cnf-contract/native-result.json
python experiments/cnf-report-contract-01/report_cli.py bound-json \
  --manifest-file /tmp/noema-cnf-contract/manifest \
  < /tmp/noema-cnf-contract/bound_json > /tmp/noema-cnf-contract/json-result.json
cmp /tmp/noema-cnf-contract/native-result.json /tmp/noema-cnf-contract/json-result.json
python experiments/cnf-report-contract-01/report_cli.py reports \
  --manifest-file /tmp/noema-cnf-contract/manifest \
  --report distributed-contradiction=/tmp/noema-cnf-contract/distributed-contradiction.json \
  --report satisfiable=/tmp/noema-cnf-contract/satisfiable.json \
  --report invented-resolvent=/tmp/noema-cnf-contract/invented-resolvent.json \
  < /tmp/noema-cnf-contract/reports
python -m unittest discover -s experiments/cnf-report-contract-01 -v
```

The two bound result files are byte-identical. The reports command prints VALID and attribution NOT_EVALUATED (legacy ordinary JSON did not explicitly transmit the bound attribution envelope), plus separate recorded-report comparison MATCH for the provided exact files. It does not fabricate the missing attribution or independently execute AXIOM. The new named-field bound envelope explicitly supplies the same attribution and source metadata as the native projection.

## What is checked

- Exact required identity, ordered cases, unique and matching explicit assertion/evidence/report pins, no missing/extra/duplicate keys.
- Closed typed values including null, true/false, zero, nested proof/witness objects and exact integer tokens (no coercion).
- Consistency of ACCEPTED, REJECTED and INCONCLUSIVE metadata, with proof/refutation/nonproof dispositions; no authority flags set.
- In bound modes only, exact speaker versus actor, declared scope and ordered evidence source identities/URLs. Native projection reads newly appended claims from the validated prior-bound row wire, never reuses unrelated prior claims. Named JSON can be equally explicit.
- Optional distinct comparison to exact provided raw report bytes (not assertion/evidence truth). A coherent but incorrect operation count can pass the common contract and then fail this separate comparison; a wrong/missing/malformed recorded identity is UNAVAILABLE, not a proof failure.

See the [specification](SPECIFICATION.md) and [formal JSON structural schema](report-fields.schema.json). Schema definitions for reports, receiving answers, bindings and bound envelopes are included. Runtime also enforces exact JSON number tokens and byte/duplicate limits, manifest identity, order, scope/URL and cross-field counts. These extra semantic checks apply equally to both carriers, not just JSON. No runtime third-party package is needed.

Exit 0 means the contract is valid and any requested provided-report comparison matched; exit 2 invalid input/contract, no partial result; exit 3 contract valid but the requested recorded comparison is unavailable or mismatched. No CLI fetches URLs or acts on a claim.

## Verification and actual replay

Independent author froze a public pinned three-report fixture with 199 outcomes (178 expected ValueError and 21 successful validation/comparison outcomes), before implementation. The fixture includes a 51-claim native append authored by hand, equivalent bound JSON, explicit old unrelated prior claim, wrong identity/actor/scope/source, null/zero, malformed nested objects and coherent false count controls. Written comparison shape and wrong-recorded-identity semantics were clarified before freeze, preserving the initial author note. The final independent fixture SHA-256 is `fe0c6406fe5e16f94d5652d8980d59b92ffe98feeb5c2c689fbf11134a5ef4b1`. Independent code review found two instances where a codec-valid embedded JSON string containing whitespace around null bypassed the intended exact-null-or-object rule. Both additional regressions first failed, then passed after requiring a genuine object for nonexact-null values; the original 199 independent outcomes and all 15 actual replay cases remained unchanged. Existing native/row codecs unchanged. Additional tests cover malformed API types, metadata result parity, CLI validation-before-stdin and failure paths. The formal structural schema's four positive objects were separately validated with a Draft 2020-12 validator.

Actual unchanged Real008 inputs were replayed offline with a separately preregistered binding/outcome expectation derived from pinned source identities, not the model answer gold:

| Actual retained input | Contract result | Attribution | Provided raw report comparison |
|---|---|---|---|
| 3 native sender row bundles | VALID ×3 | MATCH | MATCH ×3 |
| 3 legacy ordinary JSON sender arrays | VALID ×3 | NOT_EVALUATED | MATCH ×3 |
| 6 native/JSON common receiving answers | VALID ×6 | NOT_EVALUATED | MATCH ×6 |
| 3 natural-English-derived receiving answers | Rejected ×3 (missing claim_id) | Not evaluated | Not performed |

All 15 expected outcomes matched, with no modification, repair, new model call or new bound JSON invented from legacy data. This demonstrates that one explicit common contract detects the observed missing identity and can compare recorded values to exact supplied public report bytes. It neither establishes unique native advantage nor proves the mathematical claims. The optional contract is not a production language release.
