# NOEMA Participant Authentication Interoperability Vector 0.1

**Status:** one executable cross-language test vector; not a complete conformance suite.

## Purpose

This fixture pins one exact NOEMA-PARTICIPANT-AUTH/0.1 signing message and Ed25519 signature. It is intended to catch implementation drift between the Python reference implementation and an independent JavaScript/Node implementation.

## Fixture

The machine-readable fixtures are tests/interop/vectors/noema-participant-auth-0.1.json and tests/interop/vectors/noema-canonicalization-boundaries-0.1.json.

It includes:
- a complete context-bound event;
- Greek and supplementary-plane Unicode text;
- object keys U+E000 and U+10000, whose UTF-16 code-unit ordering differs from Unicode code-point ordering;
- null, booleans, arrays, nested objects, and a safe integer;
- exact signing bytes in hexadecimal;
- an Ed25519 public key and signature;
- a SHA-256 digest of the signing bytes.

The vector uses a deterministic test key. Its private seed is intentionally not published or needed for verification.

## Independent checks

- tests/validation/test_noema_sx02_interop_vectors.py checks that the Python implementation emits the exact published bytes and verifies the Ed25519 signature.
- tests/interop/verify_signing_vectors.mjs independently implements the restricted canonical JSON profile in JavaScript, checks the exact byte string and digest, verifies the same Ed25519 signature using Node's crypto implementation, and runs the shared boundary/rejection fixtures.
- Python validation tests run the same fixtures and add Python-specific rejection checks for non-string object keys, unsupported types, surrogate object keys, an embedded auth envelope, and an empty context.
- The surrogate-object-key test exposed an implementation defect: UTF-16 sorting attempted to encode the invalid key before the canonical string validator could reject it. The implementation now rejects surrogate code points in object keys before sorting, using the profile's own error type.
- The repository CI runs both checks.

## Scope and limitations

This is one positive vector, not proof of broad interoperability. It does not yet cover every Unicode escape edge case, all malformed JSON shapes, every numeric boundary combination, arrays of adversarial nested structures, or rejection behavior in more than the two current implementations. The restricted profile is not claimed to be full RFC 8785/JCS compatibility.

Additional vectors should be added for boundary and rejection cases before treating the signing profile as interoperable across independent implementations.
