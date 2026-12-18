# Run 002 — Operator/Trial Alignment Audit 001

**Status:** maintainer process correction; no gold-target changes.
**Scope:** compare the conversational packet labels/prompts used in the Claude collection with the frozen operator sheet.

## Authoritative packet mapping

The operator sheet is the source of truth for trial ID, representation, and packet message. Trial IDs must not be reassigned from memory or inferred from the semantic content of a response.

The relevant final sequence is:

| Trial ID | Operator-sheet case | Representation |
|---|---|---|
| R2T00022 | E1 | Compact JSON |
| R2T00023 | A2 | NOEMA-SX/0.2 |
| R2T00024 | E1 | NOEMA-SX/0.2 |
| R2T00025 | B2 | Controlled English |
| R2T00026 | A1 | Compact JSON |
| R2T00027 | C1 | Controlled English |
| R2T00028 | B2 | Compact JSON |
| R2T00029 | D1 | Controlled English |
| R2T00030 | A1 | NOEMA-SX/0.2 |

## Corrections to the conversational execution log

1. **R2T00025 was mislabeled B1 in the conversation.** Its exact operator-sheet message says the observation occurred during interval r2 and the decrease during interval r1. This is B2. The response must be compared with B2 gold, not B1.
2. **R2T00027 was mislabeled D1 in the conversation.** Its exact message concerns a decrease of hf and the unknown magnitude of item i1. This is C1. Compare with C1 gold, not D1.
3. **R2T00029 was issued with a message that does not match the operator sheet.** The authoritative packet is the controlled-English D1 message: item i1 states that rp_new decreased; item i2 states that the magnitude of item i1 is unknown. The conversational prompt instead described the magnitude of rp_new as unknown and a decrease by 3 units. The resulting response is retained as exploratory conversation data only and MUST NOT be captured or scored as R2T00029.
4. **R2T00030 was issued with a message that does not match the operator sheet.** The authoritative packet is the NOEMA-SX/0.2 A1 causal-relation message: a decrease event caused an alarm event. The conversational prompt instead supplied a C2-style two-assertion message about magnitude and reduction. The resulting response is retained as exploratory conversation data only and MUST NOT be captured or scored as R2T00030.

## Capture and scoring consequences

- Do not silently rewrite trial IDs, prompts, or outputs.
- Do not score the R2T00029 or R2T00030 conversational responses against the official answer key.
- Re-run the exact operator-sheet messages for R2T00029 and R2T00030 in fresh, separately isolated conversations before treating those trials as collected.
- Re-evaluate R2T00025 against B2 and R2T00027 against C1.
- The raw response strings remain immutable. Any correction to the execution mapping belongs in a separate audit record.
- This audit does not modify the frozen gold, packet generator, packet set, or semantic target schema.
- Existing SX act/item identifier normalization inconsistencies between the common instruction and frozen gold remain a separate protocol/gold issue; this audit does not adjudicate or repair them.

## Evidence boundary

This audit is based on the saved `OPERATOR-SHEET.md` and the prompts/responses visible in the conversation. It does not claim that any response was captured in the required JSONL format, that model/account context isolation was verified, or that official validation/scoring has been performed.
