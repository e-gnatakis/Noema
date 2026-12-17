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
- Broadens `cause.agent` to accept a nested term and `cause.effect` to accept a concept or nested event term.
- Broadens `magnitude.theme` to accept an item reference or nested term; `magnitude.value` to accept a value or nested term.
- Adds typed `ran(experiment, run)`, `alarm(type)`, and `quantity(amount, unit)` predicates.
- Adds `open_truth(subject, value[, preferred])` for E2's unresolved Boolean alternatives and explicit no-preference state.

No change is made to `lexicons/net_ops_02.json`, the SX parser, or the public lexical validator.

## Pair mappings

- **A1/A2:** `cause.agent` contains either an explicit `event` constructor wrapping the `reduce` content or an explicit `observe` constructor. The observation constructor carries an explicit `participant(id a)` observer and an explicit `event` argument. Both share the same effect event `event(content=alarm(type=alarm_z))`; `alarm_z` is a category label, not the event itself. These constructors exist only in the experimental registry.
- **B1/B2:** `observe.event` contains an `event` wrapper whose `content` is `reduce` with its event scope; `observe.scope` carries the observation scope. The two scopes remain independently attached.
- **C1/D1:** `magnitude.theme` references the source-provided item `#i1`; `unknown` remains a declared semantic value.
- **C2:** `magnitude.theme` contains an explicit `event(content=reduce)` expression and no event/item identifier. It does not claim cross-record co-reference with the earlier assertion.
- **D1/D2:** both `magnitude.theme` fields reference the same source item `#i1`; only the value changes from `unknown` to a typed `quantity(amount 3, unit units)`. The unit label `units` remains opaque and provisional.
- **E1:** `ran(experiment e, run r2)` is asserted with `complete no`.
- **E2:** `OPEN` carries an `open_truth` relation whose subject is the exact same `ran(experiment e, run r2)` proposition, whose value is `(alt true false)`, and whose preferred field is `not_asserted`. The working interpretation is an epistemic annotation of the open item, not an asserted second proposition; it remains research-only.

A regression test now verifies that E1's asserted proposition and E2's `open_truth.subject` are structurally identical. This prevents the contrast from accidentally changing the proposition while changing the record state.

## What this validation proves — and does not prove

Passing parser/frame/lexicon checks proves that the stored strings are syntactically accepted by the current parser and the declared experimental registry. It does not prove that the expressions preserve all English meanings or that the provisional `event` and `observe` constructors have universally agreed semantics.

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

After making event, participant, and observation constructors explicit; aligning English cases with source-supplied item identifiers; adding the versioned semantic-target validator and scorer with prior-item reference checks; correcting E1/E2 to share the explicit `ran(experiment, run)` proposition; isolating D1/D2 so only the magnitude value changes for the same item reference; and representing the A1/A2 effect as an alarm event rather than its category label, GitHub Actions Run #109 completed successfully: [run 50109755391](https://github.com/e-gnatakis/Noema/actions/runs/50109755391). Focused Run 002 suite: **62 tests, OK**. Existing repository validation suite: **238 tests, OK**. The existing public validator workflow also passed: [run 50109755142](https://github.com/e-gnatakis/Noema/actions/runs/50109755142). A-pair regressions verify the same alarm event effect in both fixtures while distinguishing event causation from observation-act causation. E-pair regressions verify identical propositions with `ASSERT`/incomplete versus `OPEN`/unresolved states. D-pair regressions verify identical source item references and base propositions, with only `unknown` versus `quantity(3, units)` changing. Earlier runs exposed and corrected fixture parenthesis errors, a baseline registry-ID mismatch, a missing CI test dependency, a test fixture that violated the causal-source schema, and several test traversal/assertion errors. These results establish structural/lexical acceptance only.

The aligned controlled-English wording is recorded in [SOURCE-CASES-REVISION-001.md](SOURCE-CASES-REVISION-001.md). It explicitly supplies the item identifiers required by SX, while keeping event descriptions free of invented event IDs. The target mappings remain draft candidates; see [SEMANTIC-ADJUDICATION-001.md](SEMANTIC-ADJUDICATION-001.md).
