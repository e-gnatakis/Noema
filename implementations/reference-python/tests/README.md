# Reference Kernel Tests

These tests exercise the experimental Python implementation against the draft 0.1 grammar and semantics.

Run from the repository root:

\`\`\`sh
PYTHONPATH=implementations/reference-python/src python -m unittest discover -s implementations/reference-python/tests -v
\`\`\`

The suite includes 500 deterministic generated valid arithmetic expressions checked against a separate test oracle, plus 1,000 deterministic seeded malformed-source cases and explicit resource-boundary tests for source size, token count, nesting, expression size, numeric overflow, and string expansion. Snapshot/event tests cover oversized records, bounded parent iterables, deeply nested malformed JSON, symlinked records, bounded idempotent reads, 250 malformed snapshot and 250 malformed event records with valid digests, eight-thread concurrent idempotent writes, and histories deeper than Python's usual recursion limit. Semantic-model tests additionally validate optional text fields, adaptation senses, and public interpretation values. The dialogue model tests cover immutable frames, strict JSON round-trips, duplicate-key and non-standard-constant rejection, question/assertion distinction, speaker attribution, conditional operators, ambiguous lexical candidates, unresolved references, uncertainty and privacy-field rejection. Workbench tests cover semantic inspection, loopback-only HTTP serving, frame validation, body-size limits, response security headers and the client-side source-text privacy boundary. The current suite also covers parser/evaluator behaviour, operator precedence, parentheses, unary operators, strings, booleans, Unicode identifiers, reserved words, CRLF line endings, undefined names, duplicate bindings, division by zero, invalid characters, malformed string escapes, multiline parenthesised expressions, CLI execution, and CLI error reporting.

Passing this small suite is not evidence of full language conformance. The specification and test suite are both incomplete and must evolve together.

Additional persistence checks exercise eight identical writes across four separate processes for each store and simulate failure at the atomic replace step to verify temporary-file cleanup and successful retry.
