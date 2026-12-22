# Run 002 · Masked packet candidate 001

**Experimental, pending protocol review.** This is a separate reproducible candidate. Packet Freeze 001 remains unchanged.

## Finding

The original decoder envelope has three fields. Inside its message text, all ten SX frames also contain their case name in the frame header, for example `(message D1)`. The 20 other messages contain no such labels. This conflicts with [protocol isolation rule 3](BLIND-DECODER-PROTOCOL-001.md#isolation-requirements). Literal exposure alone gives no evidence that a decoder used the label.

## Reproduction

Run from the checkout root with a new output directory.

```bash
python -m unittest discover -s experiments/language/run-002
python experiments/language/run-002/run002_masked.py --output-dir /tmp/noema-masked-001
```

The generator verifies the original packet, corpus and gold fingerprints. It preserves the original permutation, the ten meanings, the three representations, the gold targets and Instruction 0.2. All packet and key rows get matching IDs in a separate R2M namespace. Each SX message header uses its new trial ID. English and compact JSON messages remain byte-identical. Tests restore each header to check every other character, validate SX against the experimental lexicon and check all decoder-visible fields for exact case labels. Lowercase act IDs such as `a1` remain unchanged.

| Input | Canonical packet-set SHA-256 |
| --- | --- |
| [Freeze 001](PACKET-FREEZE-001.md) | `61c9311cedff8b87ffec1774cc68291fdd4708c4bbe8e1880eae27d2fcd768fb` |
| Masked candidate 001 | `f225645c8d962d47f1e873c1fa604d2fbd83d9e52d96eb14627fbbf352cfcb92` |

## Handling and limits

Keep the entire output directory local. The operator reads packets and metadata under `operator/`. The scoring key lives separately under `private/`. Only the instruction and message of a single packet belong in a fresh decoder conversation. Follow the [context isolation checks](CONTEXT-ISOLATION-ADDENDUM-001.md). Do not combine R2T and R2M files or reuse an earlier response.

This removes literal case labels from these fixtures. Syntax still reveals the representation. A public corpus and deterministic ordering allow prior familiarity. Separate protocol review and an explicit freeze are needed before using this candidate for a new comparison. The existing CI artifact still reproduces Freeze 001. No model evaluation is performed by this command.
