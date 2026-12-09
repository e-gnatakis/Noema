# Reference Kernel Tests

These tests exercise the experimental Python implementation against the draft 0.1 grammar and semantics.

Run from the repository root:

```sh
PYTHONPATH=implementations/reference-python/src python -m unittest discover -s implementations/reference-python/tests -v
```

The current suite covers operator precedence, parentheses, unary operators, strings, booleans, Unicode identifiers, undefined names, duplicate bindings, division by zero, and invalid characters.

Passing this small suite is not evidence of full language conformance. The specification and test suite are both incomplete and must evolve together.
