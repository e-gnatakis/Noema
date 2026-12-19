# Run 002 — Packet Freeze 001

**Status:** Generated and independently verified; frozen for the first Instruction 0.2 blind-decoding block.
**Instruction:** `NOEMA-RUN-002-INSTRUCTION/0.2`
**Generator:** `experiments/language/run-002/run002_trials.py`
**Source branch:** `research/run002-normalization-correction`
**Generator commit at freeze:** `a1d150e7d6c2518ed977a7bb9aa67381ab18259c`

## Frozen inputs

- Representation corpus profile: `NOEMA-RUN-002-REPRESENTATIONS/0.1`
- Frozen gold profile: `NOEMA-RUN-002-GOLD/0.1`
- Semantic target profile: `NOEMA-RUN-002-SEMANTIC-TARGET/0.1`
- Seed: `20261217`
- Repetitions per case and representation: `1`
- Cases: `10`
- Representations: `3` (controlled English, compact JSON, NOEMA SX/0.2)
- Expected packets: `30`

## Integrity fingerprints

| Object | SHA-256 |
|---|---|
| Shared instruction | `a7670c6730011c0106678135329d0a85341237ccb3d31ba023cbfa3343373bf3` |
| Exact canonical packet-set JSONL | `61c9311cedff8b87ffec1774cc68291fdd4708c4bbe8e1880eae27d2fcd768fb` |
| Representation corpus | `d2fb80a530780c10e749fa175584d6624911a48e75eb9ce25906f7e21e071cf5` |
| Frozen gold | `3b61609aa1a0bbb191cea34a98c4ee84e396b6c5fb0b8572819ce11a72c480db` |

## Verification

- All 30 trial IDs are unique and cover `R2T00001` through `R2T00030`.
- Every decoder packet contains exactly `trial_id`, `instruction`, and `message`.
- All packets share the exact same instruction.
- The instruction hash and packet-set hash independently recompute from the downloaded artifact.
- The artifact contains only `decoder_packets.jsonl` and `trial_metadata.json`; the private answer key is not included.
- CI verified the 10-case × 3-representation answer-key coverage and answer-key separation.
- Push and pull-request workflows both passed; the focused Run 002 suite reported 105 passing tests and the existing validation suite reported 238 passing tests.

## Operator rules

1. Keep the answer key private. Never upload it to a decoder.
2. Do not upload the ZIP or the complete packet file to a model.
3. Submit exactly one packet per fresh independent conversation, verbatim.
4. Preserve every raw model response unchanged.
5. Record the model identity/version, actual exposed settings, and UTC capture time.
6. Do not mix Instruction 0.1 outputs with this packet set.
7. Do not change the packet set or frozen gold after the first decoder output is observed. Any required change creates a new versioned freeze.

This freeze records a reproducible experimental input set. It does not establish semantic equivalence, model performance, or language superiority.
