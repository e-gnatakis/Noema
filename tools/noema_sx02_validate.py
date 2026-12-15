#!/usr/bin/env python3
"""Experimental stdlib-only NOEMA-SX/0.2 semantic preflight validator.

This is not a ratified implementation. Lexicon closure and full relation/role
schemas remain outside the supported validation subset.
"""
from __future__ import annotations
import json
import re
import sys
from tools.noema_sx02_lexicon import validate_lexicon
from tools.noema_sx02_context import ContextIntegrityError, validate_context_registry
from typing import Any

TOKEN = re.compile(r"\s*(\(|\)|[^\s()]+)")
IDENT = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")
ITEM = re.compile(r"^#[A-Za-z][A-Za-z0-9_-]*$")

class ParseError(ValueError):
    pass

class ValidationError(ValueError):
    pass

def parse(source: str, *, max_source_chars: int = 1_000_000,
          max_tokens: int = 100_000, max_depth: int = 256) -> Any:
    if not isinstance(source, str):
        raise ParseError("source must be text")
    if len(source) > max_source_chars:
        raise ParseError("source exceeds maximum character limit")
    if max_tokens < 1 or max_depth < 0:
        raise ValueError("parser limits must be positive (depth may be zero)")
    tokens, pos = [], 0
    while pos < len(source):
        match = TOKEN.match(source, pos)
        if not match:
            if source[pos:].strip() == "":
                break
            raise ParseError(f"unexpected character at offset {pos}")
        tokens.append((match.group(1), match.start(1)))
        if len(tokens) > max_tokens:
            raise ParseError("source exceeds maximum token limit")
        pos = match.end()
    if not tokens:
        raise ParseError("empty input")
    index = 0
    def read(depth: int = 0):
        nonlocal index
        if depth > max_depth:
            raise ParseError("source exceeds maximum nesting depth")
        if index >= len(tokens):
            raise ParseError("unexpected end of input")
        token, offset = tokens[index]
        index += 1
        if token == ")":
            raise ParseError(f"unexpected ')' at offset {offset}")
        if token != "(":
            return token
        node = []
        while True:
            if index >= len(tokens):
                raise ParseError(f"unclosed list beginning at offset {offset}")
            if tokens[index][0] == ")":
                index += 1
                return node
            node.append(read(depth + 1))
    tree = read()
    if index != len(tokens):
        raise ParseError(f"trailing input at offset {tokens[index][1]}")
    return tree

def tag(node: Any) -> str | None:
    return node[0] if isinstance(node, list) and node and isinstance(node[0], str) else None

def children(node: list) -> list[list]:
    return [x for x in node[1:] if isinstance(x, list)]

def field_map(node: list, allowed: set[str], required: set[str], label: str) -> dict:
    record_children = node[2:] if tag(node) == "act" else node[1:]
    if any(not isinstance(child, list) for child in record_children):
        raise ValidationError(f"{label} fields must be parenthesized records")
    result = {}
    for child in children(node):
        name = tag(child)
        if name not in allowed:
            raise ValidationError(f"unknown {label} field: {name}")
        if name in result:
            raise ValidationError(f"duplicate {label} field: {name}")
        result[name] = child
    missing = required - result.keys()
    if missing:
        raise ValidationError(f"{label} missing required field(s): {', '.join(sorted(missing))}")
    return result

def scalar(field: list, label: str) -> str:
    if len(field) != 2 or not isinstance(field[1], str):
        raise ValidationError(f"{label} must contain exactly one atom")
    return field[1]

def atom_list(field: list, label: str, minimum: int = 1) -> list[str]:
    values = field[1:]
    if len(values) < minimum or any(not isinstance(x, str) for x in values):
        raise ValidationError(f"{label} must contain at least {minimum} atom(s)")
    return values

def _ordered_subsequence(candidate: list, source: list) -> bool:
    cursor = 0
    for field in candidate:
        while cursor < len(source) and source[cursor] != field:
            cursor += 1
        if cursor >= len(source):
            return False
        cursor += 1
    return True

def _record_scalar(record: list, field_name: str) -> str | None:
    for field in record:
        if tag(field) == field_name:
            return scalar(field, field_name)
    return None

def check_quote(node: Any, known_acts: dict[str, Any]) -> None:
    if tag(node) != "quote":
        raise ValidationError("quotes field may contain only quote records")
    f = field_map(node, {"of_act","fidelity","executes","body"},
                  {"of_act","fidelity","executes","body"}, "quote")
    source_id = scalar(f["of_act"], "quote.of_act")
    if source_id not in known_acts:
        raise ValidationError("quote references unknown source act")
    fidelity = scalar(f["fidelity"], "quote.fidelity")
    if fidelity not in {"faithful","partial","uncertain"}:
        raise ValidationError("invalid quote fidelity")
    if scalar(f["executes"], "quote.executes") != "no":
        raise ValidationError("quoted records must have executes=no")
    body = f["body"]
    if tag(body) != "body" or any(not isinstance(part, list) for part in body[1:]):
        raise ValidationError("quote body must contain source act field records")
    source = known_acts[source_id]
    if not isinstance(source, dict) or not isinstance(source.get("record"), list):
        raise ValidationError("source act payload unavailable; quote fidelity cannot be verified")
    source_fields = source["record"]
    quoted_fields = body[1:]
    if not source_fields or tag(source_fields[0]) != "speaker":
        raise ValidationError("source act has no verifiable speaker field")
    if not quoted_fields or quoted_fields[0] != source_fields[0]:
        raise ValidationError("quote must preserve the original source speaker")
    for identity_tag in ("speaker", "op", "item", "author"):
        original = next((field for field in source_fields if tag(field) == identity_tag), None)
        if original is not None and original not in quoted_fields:
            raise ValidationError(f"quote must preserve source {identity_tag} metadata")
    if fidelity == "faithful":
        if quoted_fields != source_fields:
            raise ValidationError("faithful quote payload does not exactly match source act")
    elif not _ordered_subsequence(quoted_fields, source_fields):
        raise ValidationError("partial/uncertain quote contains altered, invented, or reordered source fields")
    def walk(value):
        if isinstance(value, list):
            if tag(value) == "act":
                raise ValidationError("quoted body cannot introduce a live act")
            for part in value:
                walk(part)
    walk(body)

def check_qualification(node: Any, authors: dict[str, str],
                       definition_positions: dict[str, int], position: int) -> None:
    if tag(node) != "qualify":
        raise ValidationError("REPORT qualify field must be a qualify record")
    f = field_map(node, {"by","to","direction","type","modifies"},
                  {"by","to","direction","type","modifies"}, "qualification")
    by, to = scalar(f["by"], "qualify.by"), scalar(f["to"], "qualify.to")
    if by not in authors or to not in authors:
        raise ValidationError("qualification references undefined item")
    if any(ref in definition_positions and definition_positions[ref] >= position
           for ref in (by, to)):
        raise ValidationError("forward reference in qualification")
    if scalar(f["direction"], "qualify.direction") != "qualifier_to_host":
        raise ValidationError("invalid qualification direction")
    if scalar(f["type"], "qualify.type") not in {
        "evidence_limit","scope_limit","claim_limit","report_fidelity_limit","not_asserted"
    }:
        raise ValidationError("invalid qualification type")
    if scalar(f["modifies"], "qualify.modifies") not in {
        "evidence","scope","claim","report","not_asserted"
    }:
        raise ValidationError("invalid qualification attachment")

def validate(tree: Any, context_registry: dict | None = None,
             lexicon_registry: dict | None = None) -> dict:
    if tag(tree) != "frame":
        raise ValidationError("top-level form must be (frame ...)")
    frame_names = ["profile","context","message","participants","lexicon","acts"]
    frame = field_map(tree, set(frame_names), set(frame_names), "frame")
    if len(tree) != 7 or [tag(x) for x in children(tree)] != frame_names:
        raise ValidationError("frame fields must occur once in canonical order")
    if scalar(frame["profile"], "profile") != "NOEMA-SX/0.2":
        raise ValidationError("profile must be NOEMA-SX/0.2")
    context, message, lexicon = (scalar(frame[k], k) for k in ("context","message","lexicon"))
    for label, value in (("context",context),("message",message),("lexicon",lexicon)):
        if not IDENT.fullmatch(value):
            raise ValidationError(f"invalid {label} identifier")
    participants = atom_list(frame["participants"], "participants")
    if any(not IDENT.fullmatch(p) for p in participants) or len(set(participants)) != len(participants):
        raise ValidationError("participants must be unique valid identifiers")
    acts = frame["acts"][1:]
    if not acts or any(tag(a) != "act" for a in acts):
        raise ValidationError("(acts ...) must contain only act forms")

    try:
        context_integrity = validate_context_registry(context_registry, context, participants)
    except ContextIntegrityError as error:
        raise ValidationError(str(error)) from error
    external = context_registry or {}
    if external and external.get("context") != context:
        raise ValidationError("context registry belongs to a different context")
    authors = {key: (value.get("author") if isinstance(value, dict) else value)
               for key, value in external.get("items", {}).items()}
    act_index = dict(external.get("acts", {}))
    definitions, definition_positions, asks, replies, pending = {}, {}, {}, {}, []
    for external_id, metadata in act_index.items():
        if isinstance(metadata, dict) and metadata.get("operation") == "ASK":
            record = metadata.get("record")
            if not isinstance(record, list):
                raise ValidationError(f"context registry ASK {external_id} lacks a complete source record")
            source_speaker = _record_scalar(record, "speaker")
            recipient = _record_scalar(record, "to")
            if source_speaker != metadata.get("speaker") or source_speaker not in participants:
                raise ValidationError(f"context registry ASK {external_id} has inconsistent speaker metadata")
            if recipient not in participants or recipient == source_speaker:
                raise ValidationError(f"context registry ASK {external_id} has invalid recipient")
            asks[external_id] = (source_speaker, recipient, -1)
    commitments = {p:set(external.get("commitments",{}).get(p,set())) for p in participants}
    schemas = {
      "ASSERT": ({"speaker","op","item","author","body"},set()),
      "OPEN": ({"speaker","op","item","author","body"},set()),
      "REPORT": ({"speaker","op","item","author","reporter","endorse","verify"},{"qualify"}),
      "ADOPT": ({"speaker","op","item","store"},set()),
      "SUPERSEDE": ({"speaker","op","from","to","store","retain"},set()),
      "RETRACT": ({"speaker","op","item","store"},set()),
      "DENY": ({"speaker","op","target","mode"},set()),
      "ASK": ({"speaker","op","to","request"},{"constraints","in_reply_to","about"}),
      "REPLY": ({"speaker","op","to","in_reply_to","status"},{"quotes"}),
    }
    for position, act in enumerate(acts):
        if len(act) < 2 or not isinstance(act[1],str) or not IDENT.fullmatch(act[1]):
            raise ValidationError("invalid act identifier")
        if any(not isinstance(part, list) for part in act[2:]):
            raise ValidationError("act fields must be parenthesized records")
        aid = act[1]
        if aid in act_index:
            raise ValidationError(f"duplicate act ID: {aid}")
        sp = next((x for x in children(act) if tag(x)=="speaker"),None)
        op = next((x for x in children(act) if tag(x)=="op"),None)
        if sp is None or op is None:
            raise ValidationError("act requires speaker and op")
        speaker, operation = scalar(sp,"speaker"), scalar(op,"op")
        if speaker not in participants:
            raise ValidationError(f"undeclared speaker: {speaker}")
        if operation not in schemas:
            raise ValidationError(f"unsupported top-level operation: {operation}")
        required, optional = schemas[operation]
        f = field_map(act,required|optional,required,operation)
        act_index[aid] = {"speaker":speaker,"operation":operation,"record":act[2:]}
        if operation in {"ASSERT","OPEN"}:
            item, author = scalar(f["item"],"item"), scalar(f["author"],"author")
            if not ITEM.fullmatch(item) or author != speaker:
                raise ValidationError(f"{operation} requires valid item and author=speaker")
            if item in authors:
                raise ValidationError(f"item already defined: {item}")
            if tag(f["body"]) != "body" or len(f["body"]) < 2:
                raise ValidationError(f"{operation} body must be non-empty")
            authors[item], definitions[item] = author, aid
            definition_positions[item] = position
            if operation == "ASSERT":
                commitments[speaker].add(item)
        elif operation == "REPORT":
            item, author = scalar(f["item"],"item"), scalar(f["author"],"author")
            if scalar(f["reporter"],"reporter") != speaker:
                raise ValidationError("REPORT reporter must equal speaker")
            if scalar(f["endorse"],"endorse") not in {"yes","no"}:
                raise ValidationError("invalid REPORT endorsement")
            if scalar(f["verify"],"verify") not in {"verified","unverified","not_asserted"}:
                raise ValidationError("invalid REPORT verification state")
            pending.append((item,author,"report",position))
            if "qualify" in f:
                check_qualification(f["qualify"], authors, definition_positions, position)
        elif operation == "ADOPT":
            item=scalar(f["item"],"item")
            if scalar(f["store"],"store")!="local":
                raise ValidationError("only local ADOPT is defined")
            pending.append((item,"","adopt",position)); commitments[speaker].add(item)
        elif operation == "SUPERSEDE":
            old,new=scalar(f["from"],"from"),scalar(f["to"],"to")
            if old==new or scalar(f["store"],"store")!="local" or scalar(f["retain"],"retain")!=old:
                raise ValidationError("invalid SUPERSEDE transition")
            pending.extend(((old,"","supersede",position),(new,"","supersede",position)))
            if old not in commitments[speaker]:
                raise ValidationError("SUPERSEDE source is not in speaker's local commitment store")
            commitments[speaker].discard(old); commitments[speaker].add(new)
        elif operation == "RETRACT":
            item=scalar(f["item"],"item")
            if scalar(f["store"],"store")!="local":
                raise ValidationError("only local RETRACT is defined")
            pending.append((item,speaker,"retract",position))
            if item not in commitments[speaker]:
                raise ValidationError("RETRACT target is not in speaker's local commitment store")
            commitments[speaker].remove(item)
        elif operation == "DENY":
            target=scalar(f["target"],"target")
            if scalar(f["mode"],"mode")!="proposition_false":
                raise ValidationError("unsupported DENY mode")
            pending.append((target,"","deny",position))
        elif operation == "ASK":
            to=scalar(f["to"],"to")
            if to not in participants or to==speaker:
                raise ValidationError("ASK recipient must be another declared participant")
            if tag(f["request"])!="request" or len(f["request"])<2:
                raise ValidationError("ASK requires a non-empty request record")
            asks[aid]=(speaker,to,position)
            if "about" in f:
                pending.append((scalar(f["about"],"about"),"","ask_about",position))
            if "in_reply_to" in f:
                parent=scalar(f["in_reply_to"],"in_reply_to")
                if parent not in asks:
                    raise ValidationError("clarification ASK must reference an earlier ASK in this frame")
                parent_speaker,parent_to,parent_pos=asks[parent]
                if parent_to!=speaker or parent_speaker!=to or parent_pos>=position:
                    raise ValidationError("clarification ASK participants/order do not match parent ASK")
        elif operation == "REPLY":
            to=scalar(f["to"],"to"); target=scalar(f["in_reply_to"],"in_reply_to")
            if to not in participants or to==speaker:
                raise ValidationError("REPLY recipient must be another declared participant")
            if scalar(f["status"],"status") not in {"complete","partial","unable"}:
                raise ValidationError("invalid REPLY status")
            replies[aid]=(target,speaker,to,position)
            pending.append((target,aid,"reply",position))
            if "quotes" in f:
                if tag(f["quotes"])!="quotes" or len(f["quotes"])<2:
                    raise ValidationError("quotes field must contain at least one quote")
                for q in f["quotes"][1:]:
                    known_quote_sources = dict(external.get("acts", {}))
                    known_quote_sources.update({key: value for key, value in act_index.items() if key != aid})
                    check_quote(q, known_quote_sources)

    for ref, owner, kind, ref_position in pending:
        if kind=="ask_about":
            if ref not in authors:
                raise ValidationError(f"clarification references undefined item: {ref}")
            if ref in definition_positions and definition_positions[ref] >= ref_position:
                raise ValidationError(f"forward reference to item: {ref}")
            continue
        if kind=="reply":
            if ref not in asks:
                raise ValidationError(f"REPLY target is not an ASK act: {ref}")
            asker,recipient,ask_pos=asks[ref]
            target,speaker,to,reply_pos=replies[owner]
            if recipient!=speaker or asker!=to:
                raise ValidationError("REPLY participants do not match referenced ASK")
            if ask_pos>=reply_pos:
                raise ValidationError("ASK must precede REPLY")
            continue
        if ref not in authors:
            raise ValidationError(f"reference to undefined item: {ref}")
        if ref in definition_positions and definition_positions[ref] >= ref_position:
            raise ValidationError(f"forward reference to item: {ref}")
        if owner and authors[ref]!=owner:
            raise ValidationError(f"author mismatch for {ref}")
        if kind=="retract" and definitions.get(ref) in act_index:
            if act_index[definitions[ref]]["speaker"]!=owner:
                raise ValidationError("RETRACT must target speaker's own item")
    lexical_result = validate_lexicon(tree, lexicon_registry) if lexicon_registry is not None else None
    return {"profile":"NOEMA-SX/0.2","context":context,"message":message,
            "lexicon":lexicon,"participants":len(participants),"acts":len(acts),
            "items_defined":len(definitions),
            "context_integrity":context_integrity,
            "lexicon_validation": lexical_result or "not_run: supply a registry to enable lexical closure",
            "validator_scope":"closed top-level schemas; nested quote/qualification subset; lexical and relation-role checks run when registry supplied"}

def main(argv: list[str]) -> int:
    if len(argv) not in {2,3}:
        print("usage: noema_sx02_validate.py FILE [LEXICON_JSON]",file=sys.stderr); return 2
    try:
        with open(argv[1],encoding="utf-8") as handle:
            tree = parse(handle.read())
        registry = None
        if len(argv) == 3:
            with open(argv[2],encoding="utf-8") as handle:
                registry = json.load(handle)
        result=validate(tree, lexicon_registry=registry)
    except (OSError,ValueError,ParseError,ValidationError) as error:
        print(f"INVALID: {error}",file=sys.stderr); return 1
    print("VALID (experimental NOEMA-SX/0.2 preflight subset)")
    for key,value in result.items(): print(f"{key}: {value}")
    return 0

if __name__=="__main__":
    raise SystemExit(main(sys.argv))
