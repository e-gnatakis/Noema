"""Small, dependency-free reference interpreter for the NOEMA core draft.

This is an experimental executable model, not a stable language implementation.
"""

from __future__ import annotations

from dataclasses import dataclass
import ast
import re
from typing import Any


class NoemaError(Exception):
    """Base class for source-level NOEMA errors."""


class NoemaSyntaxError(NoemaError):
    pass


class NoemaNameError(NoemaError):
    pass


class NoemaTypeError(NoemaError):
    pass


class NoemaEvaluationError(NoemaError):
    pass


@dataclass(frozen=True)
class Token:
    kind: str
    value: Any
    line: int
    column: int


@dataclass(frozen=True)
class ExecutionResult:
    output: tuple[str, ...]
    variables: dict[str, Any]


_TOKEN_RE = re.compile(
    r'(?P<SPACE>[ \t]+)'
    r'|(?P<COMMENT>\#[^\n]*)'
    r'|(?P<NUMBER>(?:\d+\.\d+|\d+))'
    r'|(?P<STRING>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<IDENT>(?:[^\W\d]|_)\w*)'
    r'|(?P<OP>[+*/()=;\-])'
    r'|(?P<NEWLINE>\n)'
)


def _lex(source: str) -> list[Token]:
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
                    value = float(raw) if "." in raw else int(raw)
                elif kind == "STRING":
                    value = ast.literal_eval(raw)
                tokens.append(Token(kind, value, line, column))
            column += len(raw)
        pos = match.end()
    tokens.append(Token("EOF", None, line, column))
    return tokens


class _Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.index = 0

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
                f"Expected {expected} at {current.line}:{current.column}; "
                f"found {current.value!r}"
            )
        return token

    def separators(self) -> None:
        while self.accept("NEWLINE") or self.accept("OP", ";"):
            pass

    def parse(self) -> list[tuple]:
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
        return self.additive()

    def additive(self) -> tuple:
        node = self.multiplicative()
        while self.current().kind == "OP" and self.current().value in {"+", "-"}:
            op = self.advance().value
            node = ("binary", op, node, self.multiplicative())
        return node

    def multiplicative(self) -> tuple:
        node = self.unary()
        while self.current().kind == "OP" and self.current().value in {"*", "/"}:
            op = self.advance().value
            node = ("binary", op, node, self.unary())
        return node

    def unary(self) -> tuple:
        if self.current().kind == "OP" and self.current().value in {"+", "-"}:
            op = self.advance().value
            return ("unary", op, self.unary())
        return self.primary()

    def primary(self) -> tuple:
        token = self.current()
        if token.kind == "NUMBER":
            self.advance()
            return ("literal", token.value)
        if token.kind == "STRING":
            self.advance()
            return ("literal", token.value)
        if token.kind == "IDENT":
            self.advance()
            if token.value == "true":
                return ("literal", True)
            if token.value == "false":
                return ("literal", False)
            return ("name", token.value)
        if self.accept("OP", "("):
            while self.accept("NEWLINE"):
                pass
            node = self.expression()
            while self.accept("NEWLINE"):
                pass
            self.expect("OP", ")")
            return node
        raise NoemaSyntaxError(
            f"Expected an expression at {token.line}:{token.column}"
        )


def _evaluate(node: tuple, environment: dict[str, Any]) -> Any:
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
        return value if op == "+" else -value
    if kind == "binary":
        op = node[1]
        left = _evaluate(node[2], environment)
        right = _evaluate(node[3], environment)
        if op == "+" and isinstance(left, str) and isinstance(right, str):
            return left + right
        numeric = (int, float)
        if (
            isinstance(left, bool)
            or isinstance(right, bool)
            or not isinstance(left, numeric)
            or not isinstance(right, numeric)
        ):
            raise NoemaTypeError(
                f"Operator {op} requires two numbers (or two strings for +)"
            )
        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "/":
            if right == 0:
                raise NoemaEvaluationError("Division by zero")
            return left / right
    raise NoemaEvaluationError(f"Unsupported expression node: {kind}")


def run(source: str) -> ExecutionResult:
    """Parse and execute a NOEMA core-draft program."""
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    statements = _Parser(_lex(source)).parse()
    environment: dict[str, Any] = {}
    output: list[str] = []
    for statement in statements:
        if statement[0] == "let":
            _, name, expression = statement
            if name in environment:
                raise NoemaNameError(
                    f"Name already defined in this scope: {name}"
                )
            environment[name] = _evaluate(expression, environment)
        elif statement[0] == "print":
            value = _evaluate(statement[1], environment)
            output.append(
                str(value).lower() if isinstance(value, bool) else str(value)
            )
    return ExecutionResult(tuple(output), dict(environment))
