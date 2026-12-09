"""Small, dependency-free reference interpreter for the NOEMA core draft.

This is an experimental executable model, not a stable language implementation.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import re
from typing import Any


class NoemaError(Exception):
    """Base class for source-level NOEMA errors."""


class NoemaSyntaxError(NoemaError):
    """Raised when source text does not match the draft grammar."""


class NoemaNameError(NoemaError):
    """Raised for unknown names and duplicate immutable bindings."""


class NoemaTypeError(NoemaError):
    """Raised when an operator receives unsupported value types."""


class NoemaEvaluationError(NoemaError):
    """Raised when a valid expression cannot be evaluated."""


@dataclass(frozen=True)
class Token:
    """One lexer token with a 1-based source location."""

    kind: str
    value: Any
    line: int
    column: int


@dataclass(frozen=True)
class ExecutionResult:
    """Observable output and final bindings from one program execution.

    The dataclass prevents field reassignment; ``variables`` is a copied
    snapshot, not a deeply immutable mapping.
    """

    output: tuple[str, ...]
    variables: dict[str, Any]


MAX_SOURCE_CHARS = 1_000_000
MAX_TOKENS = 100_000
MAX_INTEGER_DIGITS = 1_024
MAX_INTEGER_RESULT_BITS = 4_096
MAX_STRING_CHARS = 1_000_000
MAX_PARSE_NESTING = 64
MAX_EXPRESSION_NODES = 128


_TOKEN_RE = re.compile(
    r'(?P<SPACE>[ \t]+)'
    r'|(?P<COMMENT>\#[^\n]*)'
    r'|(?P<NUMBER>(?:\d+\.\d+|\d+))'
    r'|(?P<STRING>"(?:\\.|[^"\\\r\n])*"|\'(?:\\.|[^\'\\\r\n])*\')'
    r'|(?P<IDENT>(?:[^\W\d]|_)\w*)'
    r'|(?P<OP>[+*/()=;\-])'
    r'|(?P<NEWLINE>\n)'
)


def _decode_string_literal(raw: str) -> str:
    """Decode the small, host-language-independent NOEMA string escape set.

    Supported escapes are backslash, either quote, newline, carriage return,
    tab, NUL, and Unicode code points written as \\uXXXX or \\UXXXXXXXX.
    Python's own string-literal grammar is deliberately not inherited.
    """
    body = raw[1:-1]
    decoded: list[str] = []
    index = 0
    simple_escapes = {
        "\\": "\\",
        '"': '"',
        "'": "'",
        "n": "\n",
        "r": "\r",
        "t": "\t",
        "0": "\0",
    }

    while index < len(body):
        character = body[index]
        if character != "\\":
            decoded.append(character)
            index += 1
            continue

        index += 1
        if index >= len(body):
            raise ValueError("trailing backslash in string literal")

        escape = body[index]
        if escape in simple_escapes:
            decoded.append(simple_escapes[escape])
            index += 1
            continue

        if escape in {"u", "U"}:
            width = 4 if escape == "u" else 8
            digits = body[index + 1:index + 1 + width]
            if len(digits) != width or any(
                digit not in "0123456789abcdefABCDEF" for digit in digits
            ):
                raise ValueError(f"\\{escape} escape requires {width} hexadecimal digits")
            codepoint = int(digits, 16)
            if codepoint > 0x10FFFF or 0xD800 <= codepoint <= 0xDFFF:
                raise ValueError("Unicode escape is not a valid scalar value")
            decoded.append(chr(codepoint))
            index += width + 1
            continue

        raise ValueError(f"unsupported escape sequence: \\{escape}")

    return "".join(decoded)


def _lex(source: str) -> list[Token]:
    """Convert source text into tokens while retaining line and column data."""
    tokens: list[Token] = []
    line, column, pos = 1, 1, 0
    while pos < len(source):
        match = _TOKEN_RE.match(source, pos)
        if not match:
            excerpt = source[pos:pos + 12].splitlines()[0]
            raise NoemaSyntaxError(f"Unexpected character at {line}:{column}: {excerpt!r}")
        kind = match.lastgroup
        raw = match.group()
        if kind == "NEWLINE":
            tokens.append(Token("NEWLINE", raw, line, column))
            line, column = line + 1, 1
        else:
            if kind not in {"SPACE", "COMMENT"}:
                value: Any = raw
                if kind == "NUMBER":
                    if "." in raw:
                        value = float(raw)
                        if not math.isfinite(value):
                            raise NoemaSyntaxError(
                                f"Numeric literal is outside the finite range at {line}:{column}"
                            )
                    else:
                        if len(raw) > MAX_INTEGER_DIGITS:
                            raise NoemaSyntaxError(
                                f"Integer literal exceeds {MAX_INTEGER_DIGITS} digits at {line}:{column}"
                            )
                        value = int(raw)
                elif kind == "STRING":
                    # Decode only NOEMA-defined escapes, rather than inheriting
                    # Python string-literal behaviour from the host implementation.
                    try:
                        value = _decode_string_literal(raw)
                    except ValueError as exc:
                        raise NoemaSyntaxError(
                            f"Invalid string literal at {line}:{column}: {exc}"
                        ) from exc
                tokens.append(Token(kind, value, line, column))
            column += len(raw)
        if len(tokens) > MAX_TOKENS:
            raise NoemaSyntaxError(
                f"Program exceeds the {MAX_TOKENS}-token implementation limit"
            )
        pos = match.end()
    if len(tokens) >= MAX_TOKENS:
        raise NoemaSyntaxError(
            f"Program exceeds the {MAX_TOKENS}-token implementation limit"
        )
    tokens.append(Token("EOF", None, line, column))
    return tokens


class _Parser:
    """Recursive-descent parser for the deliberately small draft 0.1 grammar.

    Expressions are represented as tagged tuples: ``("literal", value)``,
    ``("name", name)``, ``("unary", operator, operand)``, and
    ``("binary", operator, left, right)``. Statements use ``let`` and
    ``print`` tags. Keeping this intermediate form small makes evaluation
    independent of tokenisation and parsing details.
    """

    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.index = 0
        self.nesting_depth = 0
        self.expression_nodes = 0

    def _node(self, *parts: Any) -> tuple:
        """Count expression nodes so later recursive evaluation stays bounded."""
        self.expression_nodes += 1
        if self.expression_nodes > MAX_EXPRESSION_NODES:
            token = self.current()
            raise NoemaSyntaxError(
                f"Expression exceeds {MAX_EXPRESSION_NODES} nodes at {token.line}:{token.column}"
            )
        return tuple(parts)

    def current(self) -> Token:
        return self.tokens[self.index]

    def advance(self) -> Token:
        token = self.current()
        self.index += 1
        return token

    def accept(self, kind: str, value: Any = None) -> Token | None:
        token = self.current()
        if token.kind == kind and (value is None or token.value == value):
            return self.advance()
        return None

    def expect(self, kind: str, value: Any = None) -> Token:
        token = self.accept(kind, value)
        if token is None:
            current = self.current()
            expected = repr(value) if value is not None else kind
            raise NoemaSyntaxError(
                f"Expected {expected} at {current.line}:{current.column}; found {current.value!r}"
            )
        return token

    def separators(self) -> None:
        while self.accept("NEWLINE") or self.accept("OP", ";"):
            pass

    def parse(self) -> list[tuple]:
        """Parse a complete program and reject trailing unseparated tokens."""
        statements: list[tuple] = []
        self.separators()
        while self.current().kind != "EOF":
            statements.append(self.statement())
            if self.current().kind not in {"NEWLINE", "EOF"} and not (
                self.current().kind == "OP" and self.current().value == ";"
            ):
                token = self.current()
                raise NoemaSyntaxError(
                    f"Expected a statement separator at {token.line}:{token.column}"
                )
            self.separators()
        return statements

    def statement(self) -> tuple:
        # Bound each statement independently; large programs may still contain
        # many small statements without creating a deeply recursive expression.
        self.expression_nodes = 0
        token = self.current()
        if token.kind == "IDENT" and token.value == "let":
            self.advance()
            name = self.expect("IDENT")
            if name.value in {"let", "print", "true", "false"}:
                raise NoemaSyntaxError(
                    f"Reserved keyword cannot be used as a name: {name.value}"
                )
            self.expect("OP", "=")
            return ("let", name.value, self.expression())
        if token.kind == "IDENT" and token.value == "print":
            self.advance()
            return ("print", self.expression())
        raise NoemaSyntaxError(
            f"Expected 'let' or 'print' at {token.line}:{token.column}"
        )

    def expression(self) -> tuple:
        """Parse an expression at the lowest-precedence level."""
        return self.additive()

    def additive(self) -> tuple:
        node = self.multiplicative()
        while self.current().kind == "OP" and self.current().value in {"+", "-"}:
            op = self.advance().value
            node = self._node("binary", op, node, self.multiplicative())
        return node

    def multiplicative(self) -> tuple:
        node = self.unary()
        while self.current().kind == "OP" and self.current().value in {"*", "/"}:
            op = self.advance().value
            node = self._node("binary", op, node, self.unary())
        return node

    def unary(self) -> tuple:
        """Parse recursive unary signs before a primary expression."""
        if self.current().kind == "OP" and self.current().value in {"+", "-"}:
            op = self.advance().value
            self.nesting_depth += 1
            try:
                if self.nesting_depth > MAX_PARSE_NESTING:
                    token = self.current()
                    raise NoemaSyntaxError(
                        f"Expression nesting exceeds {MAX_PARSE_NESTING} at {token.line}:{token.column}"
                    )
                operand = self.unary()
            finally:
                self.nesting_depth -= 1
            return self._node("unary", op, operand)
        return self.primary()

    def primary(self) -> tuple:
        token = self.current()
        if token.kind == "NUMBER":
            self.advance()
            return self._node("literal", token.value)
        if token.kind == "STRING":
            self.advance()
            return self._node("literal", token.value)
        if token.kind == "IDENT":
            self.advance()
            if token.value == "true":
                return self._node("literal", True)
            if token.value == "false":
                return self._node("literal", False)
            return self._node("name", token.value)
        if self.accept("OP", "("):
            self.nesting_depth += 1
            try:
                if self.nesting_depth > MAX_PARSE_NESTING:
                    raise NoemaSyntaxError(
                        f"Expression nesting exceeds {MAX_PARSE_NESTING} at {token.line}:{token.column}"
                    )
                while self.accept("NEWLINE"):
                    pass
                node = self.expression()
                while self.accept("NEWLINE"):
                    pass
                self.expect("OP", ")")
                return node
            finally:
                self.nesting_depth -= 1
        raise NoemaSyntaxError(
            f"Expected an expression at {token.line}:{token.column}"
        )


def _evaluate(node: tuple, environment: dict[str, Any]) -> Any:
    """Evaluate one parsed expression against the current immutable scope."""
    kind = node[0]
    if kind == "literal":
        return node[1]
    if kind == "name":
        name = node[1]
        if name not in environment:
            raise NoemaNameError(f"Unknown name: {name}")
        return environment[name]
    if kind == "unary":
        op, value = node[1], _evaluate(node[2], environment)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise NoemaTypeError(f"Unary {op} requires a number")
        result = value if op == "+" else -value
        if isinstance(result, int) and result.bit_length() > MAX_INTEGER_RESULT_BITS:
            raise NoemaEvaluationError("Integer result exceeds the implementation limit")
        return result
    if kind == "binary":
        op = node[1]
        left = _evaluate(node[2], environment)
        right = _evaluate(node[3], environment)
        if op == "+" and isinstance(left, str) and isinstance(right, str):
            if len(left) + len(right) > MAX_STRING_CHARS:
                raise NoemaEvaluationError("String result exceeds the implementation limit")
            return left + right
        numeric = (int, float)
        if (isinstance(left, bool) or isinstance(right, bool)
                or not isinstance(left, numeric) or not isinstance(right, numeric)):
            raise NoemaTypeError(
                f"Operator {op} requires two numbers (or two strings for +)"
            )
        if op == "/" and right == 0:
            raise NoemaEvaluationError("Division by zero")
        try:
            if op == "+":
                result = left + right
            elif op == "-":
                result = left - right
            elif op == "*":
                result = left * right
            elif op == "/":
                result = left / right
            else:
                raise NoemaEvaluationError(f"Unsupported numeric operator: {op}")
        except OverflowError as exc:
            raise NoemaEvaluationError("Numeric result exceeds the implementation range") from exc
        if isinstance(result, int) and result.bit_length() > MAX_INTEGER_RESULT_BITS:
            raise NoemaEvaluationError("Integer result exceeds the implementation limit")
        if isinstance(result, float) and not math.isfinite(result):
            raise NoemaEvaluationError("Numeric result is not finite")
        return result
    raise NoemaEvaluationError(f"Unsupported expression node: {kind}")


def run(source: str) -> ExecutionResult:
    """Parse and execute one draft 0.1 program.

    Each call starts with an empty flat scope. Bindings cannot be reassigned;
    output is captured in the returned result rather than written to stdout.
    """
    if not isinstance(source, str):
        raise NoemaSyntaxError("Source program must be text")
    if len(source) > MAX_SOURCE_CHARS:
        raise NoemaSyntaxError(
            f"Source exceeds the {MAX_SOURCE_CHARS}-character implementation limit"
        )
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    statements = _Parser(_lex(source)).parse()
    environment: dict[str, Any] = {}
    output: list[str] = []
    for statement in statements:
        if statement[0] == "let":
            _, name, expression = statement
            if name in environment:
                raise NoemaNameError(f"Name already defined in this scope: {name}")
            environment[name] = _evaluate(expression, environment)
        elif statement[0] == "print":
            value = _evaluate(statement[1], environment)
            output.append(str(value).lower() if isinstance(value, bool) else str(value))
    return ExecutionResult(tuple(output), dict(environment))
