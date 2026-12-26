# Independent JavaScript receipt integrity consumer

The [replayable task receipt](task-receipt.md) is produced by the Python reference. This independently implemented JavaScript consumer checks transport-level consistency when another application receives a receipt and its exact original inputs. It does **not** parse or replay NOEMA SX, evaluate the task contract, validate the full input manifests, compute evidence counts, authenticate actors or verify scientific truth. It is not a second implementation of the full language or scientific verifier.

It independently calculates the five input SHA-256 hashes, using exact UTF-8 prior/append bytes and decoded exact evidence bytes, and canonical JSON bytes for the manifest/contract. It also recomputes the receipt body hash, checks basic envelope and input shapes, allowed recorded verdict/field states, evidence manifest binding, supplied-byte digest consistency when the recorded stage was reached, count pair consistency, compatible reason/status/issue relationships and false authority flags. These are checks on internal consistency, not a proof that recorded statements or decisions are genuine. A correctly rehashed but *inconsistent* receipt is rejected; a coherently fabricated and rehashed receipt can still pass. The test suite demonstrates that limitation and independently verifies that Python's full replay rejects that forged receipt with unchanged inputs. A trusted source, full replay or independently computed evidence is still required for stronger assurance.

## Canonical subset

The consumer implements the receipt's specified ASCII JSON encoding, not ECMAScript's default object-key ordering or a general RFC 8785 serializer. It sorts keys by Unicode code point (including supplementary-plane key ordering), escapes DEL and all non-ASCII UTF-16 code units with lowercase JSON escapes, preserves array order and exact text (no NFC/NFD normalization), and handles valid surrogate pairs while rejecting unpaired surrogates. Numbers in this receipt subset must be integers within ±9,007,199,254,740,991; the count fields are further bounded 0–999,999,999 and passed ≤ total. Decimal or exponent numeric tokens are rejected rather than silently rounded. It accepts JSON whitespace but rejects duplicate object names, including escape-equivalent names, malformed UTF-8, BOM, invalid strings, excessive nesting (>64), unsupported numbers, oversized inputs and noncanonical standard base64. Evidence bytes remain opaque; evidence is capped at 2 MiB, and the complete consumer envelope (inputs **plus receipt**) is capped at 7,285,678 bytes. The Python build input has its own cap before a receipt is included, so a near-limit build serialization can produce a receipt that exceeds this combined consumer envelope limit. Such an envelope is rejected, not silently truncated; this consumer does not promise interoperability for every Python-accepted near-limit serialization.

## Run

```sh
node --test experiments/discourse-01/test_receipt_consumer.mjs
node experiments/discourse-01/receipt_consumer.mjs < envelope.json
```

Input is an exact JSON object with `input` (the same five fields as the Python receipt build input) and `receipt` (the saved receipt object). This consumer reads stdin, opens no transcript source URL, and has no external dependencies other than Node. Exit 0 means the supplied recorded receipt is integrity-consistent, including a recorded MISMATCH or INCONCLUSIVE. Exit 2 means malformed/inconsistent input. Read the separate `receipt_status`; the consumer always returns `authenticated=false`, `sx_replayed=false`, `count_recomputed=false`, `scientific_truth_verified=false`, and `authorization_established=false` on a successful integrity check.

### Reproduce the frozen conformance cases

The seven fictional exact Python receipts and three canonical serialization vectors were generated using merged reference commit `7bf79f5f03771bf6d10425cc89efb96eff6261e4` and committed before the independent JS implementation (fixture SHA-256 `48bf2edceb5277bbffa4be2254e62994a5fca9caafc87ccf61cd44f4ce17f45a`). All seven preserve their recorded verdicts: 1 MATCH, 2 MISMATCH, 4 INCONCLUSIVE. The canonical vectors include non-normalized NFC/NFD values, supplementary and BMP object-key ordering, escapes and exact safe integer bounds. Recompute the fixture byte for byte with the Python generator:

```sh
python experiments/discourse-01/freeze_receipt_vectors.py | cmp - experiments/discourse-01/receipt-vectors.json
```

### Actual pinned Library metadata receipts

With the exact locally saved [pinned public registry](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/bb725b3310dbd913357a23c5457ac4d1336a59c4/registry/discoveries.json), generate the Python reference receipt and pipe its exact inputs and receipt to the independent consumer:

```sh
python experiments/discourse-01/demo_library_receipt_interop.py /path/to/discoveries.json match | node experiments/discourse-01/receipt_consumer.mjs
```

Substitute `wrong-count` or `tampered` for `match` to test the other two actual reference outcomes. Observed: all three integrity checks succeed and preserve respectively MATCH, MISMATCH, INCONCLUSIVE. The JavaScript result explicitly reports it did not recompute the metadata count or replay the SX ledger. This is cross-runtime byte/canonical serialization and receipt-state interoperability, not an independent foundation-model trial or a language superiority result.
