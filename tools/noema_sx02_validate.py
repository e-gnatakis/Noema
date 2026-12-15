#!/usr/bin/env python3
"""Experimental structural parser and conservative NOEMA-SX/0.2 preflight validator.

This validates a deliberately small subset of the unified research draft. It is
not a normative or complete NOEMA-SX/0.2 implementation.
"""
from __future__ import annotations

import re
import sys
from typing import Any

TOKEN = re.compile(r"\s*(\(|\)|[^\s()]+)")
IDENT = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")
ITEM = re.compile(r"^#[A-Za-z][A-Za-z0-9_-]*$")


class ParseError(ValueError):
    pass


class ValidationError(ValueError):
    pass


def parse(source: str) -> Any:
    tokens = []
    pos = 0
    while pos < len(source):
        match = TOKEN.match(source, pos)
        if not match:
            if source[pos:].strip() == "":
                break
            raise ParseError(f"unexpected character at offset {pos}")
        tokens.append((match.group(1), match.start(1)))
        pos = match.end()

    index = 0

    def read() -> Any:
        nonlocal index
        if index >= len(tokens):
            raise ParseError("unexpected end of input")
        token, offset = tokens[index]
        index += 1
        if token == ")":
            raise ParseError(f"unexpected ')' at offset {offset}")
        if token != "(":
            return token
        result = []
        while True:
            if index >= len(tokens):
                raise ParseError(f"unclosed list beginning at offset {offset}")
            if tokens[index][0] == ")":
                index += 1
                return result
            result.append(read())

    if not tokens:
        raise ParseError("empty input")
    tree = read()
    if index != len(tokens):
        raise ParseError(f"trailing input at offset {tokens[index][1]}")
    return tree


def tag(node: Any) -> str | None:
    return node[0] if isinstance(node, list) and node and isinstance(node[0], str) else None


def fields(node: list, name: str) -> list[list]:
    return [x for x in node[1:] if isinstance(x, list) and tag(x) == name]


def one(node: list, name: str, required: bool = True) -> list | None:
    found = fields(node, name)
    if len(found) > 1:
        raise ValidationError(f"duplicate ({name} ...) field")
    if not found:
        if required:
            raise ValidationError(f"missing ({name} ...) field")
        return None
    return found[0]


def scalar(node: list, name: str, required: bool = True) -> str | None:
    value = one(node, name, required)
    if value is None:
        return None
    if len(value) != 2 or not isinstance(value[1], str):
        raise ValidationError(f"({name} ...) must contain exactly one atom")
    return value[1]


def validate(tree: Any) -> dict:
    if tag(tree) != "frame":
        raise ValidationError("top-level form must be (frame ...)")
    if scalar(tree, "profile") != "NOEMA-SX/0.2":
        raise ValidationError("profile must be NOEMA-SX/0.2")

    context = scalar(tree, "context")
    message = scalar(tree, "message")
    lexicon = scalar(tree, "lexicon")
    participant_field = one(tree, "participants")
    acts_field = one(tree, "acts")

    for label, value in (("context", context), ("message", message), ("lexicon", lexicon)):
        if not value or not IDENT.fullmatch(value):
            raise ValidationError(f"invalid {label} identifier")

    participants = participant_field[1:]
    if not participants or any(not isinstance(p, str) or not IDENT.fullmatch(p) for p in participants):
        raise ValidationError("participants must be valid identifiers")
    if len(set(participants)) != len(participants):
        raise ValidationError("duplicate participant identifier")

    acts = acts_field[1:]
    if not acts or any(tag(a) != "act" for a in acts):
        raise ValidationError("(acts ...) must contain only act forms")

    act_ids: set[str] = set()
    item_authors: dict[str, str] = {}
    asks: set[str] = set()
    references: list[tuple[str, str]] = []

    for act in acts:
        if len(act) < 4:
            raise ValidationError("act requires ID, speaker, and operation")
        act_id = act[1]
        if not isinstance(act_id, str) or not IDENT.fullmatch(act_id):
            raise ValidationError("invalid act identifier")
        if act_id in act_ids:
            raise ValidationError(f"duplicate act ID: {act_id}")
        act_ids.add(act_id)

        speaker = scalar(act, "speaker")
        operation = scalar(act, "op")
        if speaker not in participants:
            raise ValidationError(f"undeclared speaker: {speaker}")

        if operation in {"ASSERT", "OPEN"}:
            item = scalar(act, "item")
            author = scalar(act, "author")
            if not ITEM.fullmatch(item or ""):
                raise ValidationError("ASSERT/OPEN requires a valid item ID")
            if author != speaker:
                raise ValidationError("ASSERT/OPEN author must equal speaker")
            if item in item_authors:
                raise ValidationError(f"item already defined: {item}")
            item_authors[item] = author

        elif operation == "REPORT":
            item = scalar(act, "item")
            author = scalar(act, "author")
            reporter = scalar(act, "reporter")
            scalar(act, "endorse")
            scalar(act, "verify")
            if reporter != speaker:
                raise ValidationError("REPORT reporter must equal speaker")
            references.append((item, author))

        elif operation == "ADOPT":
            item = scalar(act, "item")
            if scalar(act, "store") != "local":
                raise ValidationError("only local ADOPT is defined")
            references.append((item, ""))

        elif operation == "SUPERSEDE":
            old = scalar(act, "from")
            new = scalar(act, "to")
            if scalar(act, "store") != "local" or scalar(act, "retain") != old:
                raise ValidationError("SUPERSEDE requires local store and retain matching from")
            references.extend(((old, ""), (new, "")))

        elif operation == "RETRACT":
            references.append((scalar(act, "item"), speaker))

        elif operation == "DENY":
            references.append((scalar(act, "target"), ""))
            if scalar(act, "mode") != "proposition_false":
                raise ValidationError("unsupported DENY mode")

        elif operation == "ASK":
            recipient = scalar(act, "to")
            if recipient not in participants or recipient == speaker:
                raise ValidationError("ASK recipient must be another declared participant")
            asks.add(act_id)

        elif operation == "REPLY":
            recipient = scalar(act, "to")
            reply_to = scalar(act, "in_reply_to")
            if recipient not in participants or recipient == speaker:
                raise ValidationError("REPLY recipient must be another declared participant")
            references.append((reply_to, "ACT"))

        else:
            raise ValidationError(f"unsupported top-level operation: {operation}")

    for ref, expected in references:
        if expected == "ACT":
            if ref not in asks:
                raise ValidationError(f"REPLY target is not an ASK act: {ref}")
        elif ref not in item_authors:
            raise ValidationError(f"reference to undefined item: {ref}")
        elif expected and item_authors[ref] != expected:
            raise ValidationError(f"author mismatch for {ref}")

    return {
        "profile": "NOEMA-SX/0.2",
        "context": context,
        "message": message,
        "lexicon": lexicon,
        "participants": len(participants),
        "acts": len(acts),
        "items": len(item_authors),
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: noema_sx02_validate.py FILE", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as handle:
            result = validate(parse(handle.read()))
    except (OSError, ParseError, ValidationError) as error:
        print(f"INVALID: {error}", file=sys.stderr)
        return 1
    print("VALID (experimental structural subset only)")
    for key, value in result.items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
