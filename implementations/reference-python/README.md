# Python Reference Kernel

**Status:** Experimental proof of concept — not a production compiler or stable implementation.

This implementation provides an executable model of the small language subset in:
- [Core grammar](../../specifications/language-v0.1/GRAMMAR.md)
- [Core semantics](../../specifications/language-v0.1/SEMANTICS.md)

Python is used only to make the first reference model quick to inspect and test. This is not a decision that Python will be used to implement a future production compiler or runtime.

## Requirements

- Python 3.10 or newer
- No third-party dependencies

## Run the tests

From this directory's repository root:

```sh
python -m unittest discover -s tests -v
```

## Try the interpreter

With the source directory on the Python import path:

```sh
PYTHONPATH=implementations/reference-python/src python -c 'from noema import run; print(run("let answer = 6 * 7\\nprint answer").output)'
```

Expected output:

```text
('42',)
```

## Implemented

- lexer and recursive-descent parser;
- `let` bindings and `print` statements;
- integers, decimals, strings, booleans;
- arithmetic, unary operators, parentheses;
- Unicode identifiers, including Greek letters;
- explicit syntax, name, type, and evaluation exceptions.

## Not implemented

- semantic lexicons, contexts, or multiple interpretations;
- static type checking;
- functions, modules, control flow, or user-defined types;
- compiler, bytecode, or virtual machine;
- sandboxing or production security boundaries.

The implementation is deliberately small so that the language design can change without preserving accidental complexity.
