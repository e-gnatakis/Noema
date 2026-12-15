# NOEMA Participant Authentication Interoperability Vector 0.1

**Status:** one executable cross-language test vector; not a complete conformance suite.

## Purpose

This fixture pins one exact NOEMA-PARTICIPANT-AUTH/0.1 signing message and Ed25519 signature. It is intended to catch implementation drift between the Python reference implementation and an independent JavaScript/Node implementation.

## Fixture

The machine-readable fixture is tests/interop/vectors/noema-participant-auth-0.1.json.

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
- tests/interop/verify_signing_vectors.mjs independently implements the restricted canonical JSON profile in JavaScript, checks the exact byte string and digest, and verifies the same Ed25519 signature using Node's crypto implementation.
- The repository CI runs both checks.

## Scope and limitations

This is one positive vector, not proof of broad interoperability. It does not yet cover every Unicode escape edge case, malformed input, negative integers, maximum safe integers, arrays of adversarial nested structures, or cross-language rejection behavior. The restricted profile is not claimed to be full RFC 8785/JCS compatibility.

Additional vectors should be added for boundary and rejection cases before treating the signing profile as interoperable across independent implementations.
