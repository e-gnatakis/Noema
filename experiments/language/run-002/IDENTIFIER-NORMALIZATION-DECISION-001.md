# Run 002 — Source-Identifier Normalization Decision 001

**Status:** Implemented and validated on PR #33. The focused Run 002 suite passed 105 tests, the existing validation suite passed 238 tests, and the 30-packet Instruction 0.2 set is frozen in `PACKET-FREEZE-001.md`.
**Scope:** Semantic-target normalization of source act IDs and item-reference syntax.
**Does not modify:** Frozen gold 0.1, raw conversational outputs, the public SX/0.2 grammar, or the experimental lexicon.

## Finding

The frozen gold targets intentionally normalize representation-local identifiers:
- `act_id` is `null` because source act labels such as `a1` and `a2` identify syntax-level records, not semantic content shared across representations.
- Item identifiers use their semantic label without the SX reference marker: `#i1` becomes `i1`.

However, the Run 002 instruction 0.1 tells decoders to preserve source act identifiers and item identifiers exactly. This conflicts with the frozen target and makes a structurally faithful SX reconstruction disagree with gold on those fields.

## Decision

For a normalized semantic target, the decoder instruction must explicitly distinguish semantic identifiers from representation syntax:

1. Set `act_id: null` for every output record in this pilot. Source act labels are representation-local and must not be copied into the normalized target.
2. Normalize item identifiers by removing exactly one leading SX reference marker `#`, when present. Preserve the remaining identifier exactly (for example, `#i1` → `i1`; `i1` remains `i1`).
3. Do not invent, merge, or otherwise rewrite item identifiers.
4. Keep raw source messages and raw decoder outputs unchanged.

This is a target-normalization rule for Run 002, not a change to the meaning or syntax of NOEMA-SX/0.2.

## Execution consequence

- Do not silently edit `gold-targets-0.1.json`; its freeze remains historically intact.
- Instruction 0.1 captures remain exploratory and must not be presented as clean official structural scores under the conflicting rule.
- Instruction 0.2 is published, the capture validator accepts only 0.2, and the regenerated 30-packet set and its hashes are recorded in `PACKET-FREEZE-001.md`.
- Re-run the affected decoder blocks under fresh conversations using the same regenerated packet set. Do not mix instruction 0.1 and 0.2 outputs in one scored comparison.
- Preserve all earlier outputs as immutable exploratory observations; they may still inform qualitative error analysis with the identifier discrepancy explicitly excluded.

## Why this is necessary

A single normalized gold target is used to compare controlled English, compact JSON, and SX/0.2. Representation-local syntax identifiers must therefore be normalized by the instruction, not left to decoder interpretation. Otherwise, the experiment confounds semantic reconstruction with identifier-copying policy.

## Evidence boundary

This decision resolves a protocol inconsistency only. It does not establish semantic equivalence, validate the frozen gold independently, or demonstrate cross-model fidelity.
