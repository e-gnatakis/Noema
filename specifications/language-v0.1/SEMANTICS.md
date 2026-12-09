# NOEMA Core Semantics — Draft 0.1

**Status:** Provisional operational description for the first executable kernel.

## 1. Scope

This document defines the observable behaviour of the small executable subset in \`GRAMMAR.md\`. It does not define the complete meaning model or the proposed lexicon/context system.

## 2. Values

The current kernel supports:
- integers;
- decimal floating-point numbers;
- strings;
- booleans.

There is no implicit conversion between booleans, numbers, and strings.

## 3. Bindings

A \`let name = expression\` statement evaluates the expression and binds its value to \`name\`.

- Bindings are immutable.
- A name may be defined only once in the current program scope.
- A name must be defined before it is read.
- Names are case-sensitive.
- Reserved words \`let\`, \`print\`, \`true\`, and \`false\` cannot be binding names.
- There is one flat scope in this kernel; nested scopes are not yet specified.

## 4. Evaluation order

- Statements execute in source order.
- Binary expressions evaluate the left operand before the right operand.
- Parentheses override operator precedence.
- LF and CRLF line endings are accepted by the reference interpreter.
- Arithmetic is deterministic for the same implementation, input, and runtime numeric model.
- The reference interpreter uses the host language's integer and IEEE-style floating-point behaviour. A future normative numeric model must specify overflow, precision, rounding, and cross-platform reproducibility.

## 5. Operators

| Operator | Supported operands | Behaviour |
|---|---|---|
| \`+\` | two numbers | numeric addition |
| \`+\` | two strings | concatenation |
| \`-\` | two numbers | subtraction |
| \`*\` | two numbers | multiplication |
| \`/\` | two numbers, nonzero divisor | division |
| unary \`+\` | number | identity |
| unary \`-\` | number | arithmetic negation |

Booleans are not treated as numbers. Mixed-type operations are errors. Division by zero is an evaluation error.

## 6. Output

\`print expression\` evaluates the expression and appends its textual representation to the program output. Boolean output is lowercase (\`true\` or \`false\`).

The current output mechanism is a test harness convenience, not a final I/O or effects model.

## 7. Errors

The reference implementation distinguishes:
- syntax errors: source cannot be parsed;
- name errors: an identifier is unknown or already bound;
- type errors: an operator receives unsupported operand types;
- evaluation errors: a valid expression cannot be evaluated, such as division by zero.

Error message wording is not yet a stable compatibility contract. Error categories and source locations will be specified more precisely in a later revision.

## 8. Open semantic questions

- Should bindings be immutable by default in the full language?
- What numeric model should be normative?
- Should strings be a primitive type or a structured text value?
- How should Unicode normalization affect identifier equality?
- How should context participate in semantic resolution?
- How should a program represent a meaning that remains intentionally ambiguous?
- Which constructs require compile-time resolution and which may be resolved at runtime?

## 9. Conformance

A conforming implementation of this draft must agree on valid program structure, binding rules, reserved words, operator precedence, operand compatibility, statement order, and observable output for the published test cases. Floating-point edge cases are excluded until the numeric model is formalised.
