# Run 002 — SX Candidate Validation Report 001

**Status:** Candidate syntax and lexical validation submitted to the dedicated GitHub Actions workflow. This is not a semantic-equivalence verdict and does not freeze Run 002.

## What was tested

Ten candidate frames, A1–E2, are stored in `fixtures/`. Each is checked through the existing SX/0.2 parser and frame validator, then against:
1. the unchanged public `net_ops_02` registry; and
2. an isolated research-only registry, `run002_experimental_lexicon.json`.

The test contract expects all ten frames to parse and pass frame validation. C1 and D1 are positive controls for the existing registry. A1, A2, B1, B2, C2, D2, E1, and E2 are expected to fail lexical validation against the existing registry and pass only against the isolated experimental registry.

## Experimental lexical additions

The experimental registry is copied from `net_ops_02` and changes only its own isolated copy:
- Adds scope `r1`, concepts `alarm_z`, `e`, and `units`, and value atom `3`.
- Broadens `cause.agent` to accept a nested term and `cause.effect` to accept a concept.
- Broadens `magnitude.theme` to accept an item reference or nested term; `magnitude.value` to accept a value or nested term.
- Adds typed `experiment(id, run)` and `quantity(amount, unit)` predicates.
- Adds `open_truth(subject, value)` for the E2 unresolved Boolean alternative.

No change is made to `lexicons/net_ops_02.json`, the SX parser, or the public lexical validator.

## Pair mappings

- **A1/A2:** `cause.agent` contains either a nested `reduce` event description or a nested `obs` observation description. The top-level assertion speaker `a` is the observer in A2; the current public role type system has no explicit participant-valued nested role. This is a case-specific convention and a known limitation, not a general observer binding.
- **B1/B2:** `obs.event` contains `reduce` with its event scope; `obs.scope` carries the observation scope. The two scopes remain independently attached.
- **C1/D1:** `magnitude.theme` references the source-provided item `#i1`; `unknown` remains a declared semantic value.
- **C2:** `magnitude.theme` contains a nested `reduce` expression and no event/item identifier. It does not claim cross-record co-reference with the earlier assertion.
- **D2:** `magnitude.theme` contains a nested reduction expression; the numeric amount is represented by a typed `quantity` predicate. The unit label `units` remains opaque and provisional.
- **E1:** `experiment(id e, run r2)` is asserted with `complete no`.
- **E2:** `OPEN` carries an `open_truth` relation whose value is `(alt true false)`. This is a research-only relation; its intended epistemic interpretation still requires adjudication.

## What this validation proves — and does not prove

Passing parser/frame/lexicon checks proves that the stored strings are syntactically accepted by the current parser and the declared experimental registry. It does not prove that the expressions preserve all English meanings, that `obs` necessarily denotes an observation act in all contexts, or that the top-level speaker is always the observer.

The experimental registry is a compatibility probe, not a public profile update. Do not send these frames to decoders or generate gold targets until the remaining semantic questions are adjudicated.

## Execution

Focused command:

```sh
python -m unittest discover -s experiments/language/run-002 -p 'test_*.py' -v
```

Existing suite command (as used by the repository's validator workflow):

```sh
python -m unittest discover -s tests/validation -v
```

GitHub Actions Run #15 completed successfully: [run 50102011252](https://github.com/e-gnatakis/Noema/actions/runs/50102011252). Focused Run 002 suite: **35 tests, OK**. Existing repository validation suite: **238 tests, OK**. The first runs exposed and corrected fixture parenthesis errors and a baseline registry-ID mismatch; the final run includes both fixes and installs the existing `cryptography` test dependency. These are structural/lexical acceptance results only.
