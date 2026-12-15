# NOEMA-CONTEXT/0.1 — Experimental Context Registry

**Status:** experimental research contract; not a ratified NOEMA standard.

This registry envelope is an optional, machine-checkable import format for the NOEMA-SX/0.2 candidate. Its purpose is narrow: preserve source provenance and the sequence of changes when context is carried between frames or systems.

It does **not** establish cryptographic authenticity, prove that a source statement is true, or imply shared commitment between participants.

## Registry shape

A versioned registry contains:

- `schema`: exactly `NOEMA-CONTEXT/0.1`;
- `context`: the context identifier to which the registry belongs;
- `items`: immutable item-origin metadata;
- `acts`: complete imported source-act records;
- `commitments`: participant-local lists of adopted item IDs;
- `events`: an append-only, contiguous sequence of create, revise, retract, and conflict events.

Minimal illustrative example:

```json
{
  "schema": "NOEMA-CONTEXT/0.1",
  "context": "n001",
  "items": {
    "#claim1": {
      "author": "a",
      "source_context": "n001",
      "source_act": "act_a1",
      "version": "v1"
    }
  },
  "acts": {
    "act_a1": {
      "speaker": "a",
      "operation": "ASSERT",
      "record": [
        ["speaker", "a"],
        ["op", "ASSERT"],
        ["item", "#claim1"],
        ["author", "a"],
        ["body", ["pred", "claim"]]
      ]
    },
    "act_b1": {
      "speaker": "b",
      "operation": "REPORT",
      "record": [
        ["speaker", "b"],
        ["op", "REPORT"],
        ["item", "#claim1"],
        ["author", "a"],
        ["reporter", "b"]
      ]
    }
  },
  "commitments": {
    "a": ["#claim1"],
    "b": []
  },
  "events": [
    {
      "seq": 1,
      "kind": "create",
      "item": "#claim1",
      "version": "v1",
      "actor": "a",
      "source_act": "act_a1"
    },
    {
      "seq": 2,
      "kind": "revise",
      "item": "#claim1",
      "version": "v2",
      "previous": "v1",
      "actor": "b",
      "source_act": "act_b1"
    },
    {
      "seq": 3,
      "kind": "conflict",
      "item": "#claim1",
      "actor": "b",
      "source_act": "act_b1",
      "alternatives": [
        {"version": "v1", "source_act": "act_a1"},
        {"version": "v2", "source_act": "act_b1"}
      ]
    }
  ]
}
```

The example is illustrative data, not a claim that participant b has authority to rewrite a's original item. The revision is a separately attributed version event; the original item author remains immutable.

## Integrity rules enforced by the experimental validator

1. **Origin is immutable.** Each item has one author, source context, source act, and origin version. The source act must identify the same item and author.
2. **Imported acts carry source records.** The speaker recorded in metadata must match the speaker in the complete source record.
3. **Commitments are local.** Each participant's commitment list may reference only known items. One participant's adoption is not another participant's adoption.
4. **History is append-only.** Event sequence numbers begin at 1 and are contiguous. Reordering or overwriting an earlier event is rejected.
5. **Revision is linked.** A revision must identify an already-known prior version and introduce a distinct version. It does not erase the previous version or alter original authorship.
6. **Retraction is historical.** A retraction points to an existing version; it does not delete the item, its source record, or prior events.
7. **Conflict preserves alternatives.** A conflict event contains at least two distinct alternatives, each linked to an existing version and source act. The validator does not choose a winner.
8. **Source linkage is checked.** Event and alternative source acts must identify the item they are said to describe.

The current implementation does not define a distributed merge algorithm, causal ordering across disconnected histories, conflict resolution policy, cryptographic signatures, or tamper-evident storage. A sequence number orders events only within the supplied registry. A future merge protocol must preserve both histories and represent collisions explicitly rather than silently selecting one.

## Compatibility and limitations

Registries without a `schema` field are accepted only through a compatibility path and reported as `legacy_unverified`. This means the old shape can still be consumed, but the validator makes no append-only provenance guarantee for it.

The versioned registry is an experimental import contract, not a canonical serialization standard. Its validation proves only structural consistency with the checks implemented here; it cannot prove the truth, authorship in the real world, or authenticity of the underlying records.
