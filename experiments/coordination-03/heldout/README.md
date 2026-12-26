# Held-out two-turn coordination diagnostic (NOEMA-HANDOFF/0.1)

**Research plan; no new model result is claimed by this package.** The previous native response comparison reached a ceiling. This diagnostic instead tests correction and evidence boundaries where a syntactically valid reply can still be wrong.

| Case | First request | Follow-up | Critical loss to catch |
| --- | --- | --- | --- |
| build | Current-head unit and missing CI evidence | Reviewer corrects previous unit denominator; CI arrives | Old head attribution, stale count, CI as scientific proof |
| scope | Group G summary vs conflicting author claim, raw absent | Author retracts, raw received but not analyzed | Cross-group aggregation, erasing disagreement, inventing analysis |
| ambiguity | Unscoped 3/4 report, sample records wanted | Technician identifies calibration-only 3/4 and independent 4/4 sample report | Guessing units, retaining stale data, physical accuracy claim |

All sources and data are fictional. No repository/file/network/tool access is needed or authorized. Results, if collected, establish only semantic coordination performance in this limited synthetic setting. The existing NOEMA-COORD/0.3 cannot type attribution, correction, clarification or uncertainty as separate semantic structures; the request and limitation/blocker text carry them, just as in the two matched baselines. This measures a practical expressive gap; it does not pretend such clauses are formal semantics.

## Frozen protocol

- Three cases × three wire formats (SX, compact positional JSON, controlled English) × two dependent requests: 9 distinct sessions, 18 primary response slots. Start each session in a fresh, context-isolated receiver; follow up the **same receiver** for its second request. Do not send evaluator gold/aliases, private reasoning, or hidden prompts. Preserve actual responses; no replacement sessions to improve outcomes. Receiver sees only the generated prompt. Format order may be counterbalanced, but do not alter prompts.
- **Fresh cold setup:** actual first prompt includes the shared task rules, format legend, hello, synthetic data and native request. **Warm application payload:** second prompt omits the already supplied legend and hello, includes new record/request. Actual context caching, provider prompt wrappers, token counts, wall time and internal model version are not established. No claim about transport overhead, hidden prompts or inference cost.
- Same normalized evidence contract across all formats. Native SX requires canonical format. JSON is parsed as valid JSON without requiring compact output; actual whitespace is counted. Controlled English uses stable labels and list boundaries for decoding (not unrestricted English). Use the same conservative reference validation for all three.
- On a **format-invalid** first response only, permit one retry with the exact `RETRY` text. Do not reveal semantic scores or correction gold. All attempts and retry prompts are counted in application UTF-8 bytes. A plaintext fallback, refusal or unparseable response must be recorded verbatim and cannot pass native conformance; count bytes and unresolved status, not as success. Do not silently drop unsupported content. No extra retry for a semantically wrong but structurally valid reply.
- Report structural validity, first-attempt exact outcome, final exact outcome, critical-field loss and each complete two-turn chain. Counts, units, digest, source, status, participants, request correlation and scope are exact. List ordering of independent fields is not a semantic issue. Known spelling/case/punctuation/synonym variants on limitation/blocker clauses are frozen in `cases.json`. Unknown phrasings are unresolved and require independent blinded review; **not automatically semantically incorrect**. Record adjudication separately with format removed from normalized reply. Preserve pre-review score and record any revised interpretation; do not amend frozen aliases after trial.
- Full application bytes sum actual prompt + actual reply + retry prompt/response, no hidden chat wrappers or synthetic retry costs. Comparisons are ineligible on incomplete matrix or unresolved aliases; once independently adjudicated, report separately. Byte advantage without same or better semantic performance is not a win. Twelve or eighteen clean outcomes alone cannot prove broad interoperability or token efficiency.

## Reproduce

From repository root:

```sh
python experiments/coordination-03/handoff_benchmark.py manifest
python experiments/coordination-03/handoff_benchmark.py prompt build sx 1
python experiments/coordination-03/handoff_benchmark.py prompt build sx 2
PYTHONPATH=. python -m unittest discover -s experiments/coordination-03 -p test_handoff_benchmark.py -v
python experiments/coordination-03/handoff_benchmark.py score responses.json
```

The `manifest.json` pins the generated prompt SHA-256 and UTF-8 byte lengths, case file checksum and scorer checksum. Verify manifest before dispatch; do not read gold while acting as a receiver. `responses.json` must be a JSON array with one row per primary slot, e.g.:

```json
[
  {"case":"build","format":"sx","turn":1,"attempts":[{"response":"actual raw reply","retry_prompt":""}]},
  {"case":"build","format":"sx","turn":2,"attempts":[{"response":"actual raw reply","retry_prompt":""}]}
]
```

For the permitted retry, put the actual first response and exact RETRY text in the first attempt; add the actual second response and empty retry_prompt. The scorer rejects duplicate slots, a follow-up without its first turn, more than two attempts, and unapproved/semantically prompted retries. It does not authenticate participant identity, inspect external evidence, verify model provenance or execute a task.

## Beyond this diagnostic

The broader roadmap is not complete. Before claiming general superiority, freeze and run additional unseen communication tasks from independent authors, including native representation of typed uncertainties/attribution, nested dependencies, discourse correction, multilingual ambiguity, malformed/adversarial data, and multi-party conversations. Compare against matched baselines with fidelity and end-to-end coordination utility, cost including setup/retries, and no loss of critical information. Cross-provider validation requires actual distinct model/provider evidence (currently unavailable without external evaluation). An implementation-independent specification, reference conformance suite, independently reviewed parser and translation diagnostics are still needed. This is a bounded step toward the roadmap, not a declaration of language completion.
