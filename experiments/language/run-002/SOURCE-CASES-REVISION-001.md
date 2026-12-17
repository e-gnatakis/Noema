# Run 002 — controlled source cases, revision 001

**Status:** Internal maintainer adjudication draft. These English prompts are aligned with the SX fixtures and source-supplied item identifiers. They are not yet gold targets or blind decoder packets.

## Source-identity convention

Every `#iN` used by an SX `ASSERT` or `OPEN` record below is explicitly supplied in the corresponding English case. These identifiers name discourse items/records, not event occurrences. An event description has no persistent event ID unless the English case explicitly supplies one; none of these cases supplies an event ID.

The SX act labels (`a1`, `a2`) are frame-local structural handles required by the current frame syntax. They are not source-provided act IDs and must not be reconstructed as semantic identifiers.

## Pair A — event vs observation act as causal source

### A1
> Participant a asserts item i1: a decrease of hf caused an alarm of type z. The causal source is the decrease event itself, not an act of observing it.

SX: `fixtures/A1.sx`

### A2
> Participant a asserts item i1: an observation by participant a of a decrease of hf caused an alarm of type z. The causal source is the observation act, not the decrease event itself.

SX: `fixtures/A2.sx`

The effect `alarm_z` is provisionally a concept/category, not a separately identified alarm occurrence. The event and observation constructors are explicitly distinct. The event descriptions in these cases do not carry persistent IDs.

## Pair B — independent scope attachment

### B1
> Participant a asserts item i1: participant a observed that hf decreased during interval r2. The observation was recorded during interval r1.

SX: `fixtures/B1.sx`

### B2
> Participant a asserts item i1: participant a observed during interval r2 that hf decreased during interval r1.

SX: `fixtures/B2.sx`

In B1, event scope is r2 and observation scope is r1. In B2, event scope is r1 and observation scope is r2.

## Pair C — explicit item reference vs event expression

### C1
> Participant a asserts item i1 that hf decreased. Participant a asserts item i2 that the magnitude of item i1 is unknown.

SX: `fixtures/C1.sx`

### C2
> Participant a asserts item i1 that hf decreased. Participant a asserts item i2 that a decrease of hf has unknown magnitude. The source supplies no separate item reference for the decrease event in item i2.

SX: `fixtures/C2.sx`

C2 deliberately does not use “that decrease” or otherwise assert cross-record co-reference. The nested event expression is not an alias for item i1.

## Pair D — unknown magnitude vs known quantity without event identity

### D1
> Participant a asserts item i1 that hf decreased. Participant a asserts item i2 that the magnitude of item i1 is unknown.

SX: `fixtures/D1.sx`

### D2
> Participant a asserts item i1 that hf decreased. Participant a asserts item i2 that a decrease of hf has magnitude 3 units. The source supplies no separate item reference for the decrease event in item i2.

SX: `fixtures/D2.sx`

The assertion items i1 and i2 are supplied identifiers. Neither is used as an event identifier in the magnitude expression. The unit label “units” is opaque and provisional.

## Pair E — incomplete assertion vs unresolved truth

### E1
> Participant a asserts item i1 that experiment e ran in r2. The assertion record is incomplete; the proposition is nevertheless asserted, not left unresolved.

SX: `fixtures/E1.sx`

### E2
> Participant a opens item i1: whether experiment e ran in r2 remains unresolved; both “ran” and “did not run” remain possible, with no preferred alternative.

SX: `fixtures/E2.sx`

E1's `complete no` qualifies the assertion record. E2 uses an `OPEN` item and an explicit `open_truth` relation with the alternatives true and false. The latter is a research-only relation and still requires semantic adjudication; lexical acceptance alone does not establish that it is the right expression of NOEMA's open-item semantics.

## Adjudication status

- A: structurally represented by distinct `event` and `observe` constructors; alarm effect type is provisional.
- B: both scopes are explicitly and independently attached.
- C: source wording avoids unsupported anaphoric co-reference; item reference and event expression are distinct.
- D: known item identity/unknown magnitude is contrasted with a typed event expression/known quantity; no event ID is fabricated.
- E: incomplete assertion and unresolved truth have distinct SX forms; the precise E2 open-item interpretation remains a semantic question.

These are controlled source prompts for the next target-mapping review. Do not generate gold targets or decoder packets until the remaining semantic questions are resolved.
