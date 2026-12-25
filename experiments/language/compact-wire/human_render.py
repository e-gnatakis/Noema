"""Noncanonical explanatory inspection of validated Run002 semantic objects."""
import json

from codec import canonical
from run002_semantic_target import validate_run002_target

MAX_RENDER_BYTES = 8 * 1024 * 1024


def literal(value):
    # Quote all source atoms/identifiers; escape newlines, terminal controls,
    # non-ASCII and bidi controls instead of letting source text spoof labels.
    return json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(",", ":"))


def expression(node, indent=0):
    """Render a validator-approved node; do not infer facts or translate roles."""
    pad = " " * indent
    if isinstance(node, str):
        return [pad + "Source atom: " + literal(node)]
    kind = node["kind"]
    if kind == "proposition":
        lines = [pad + "Proposition: " + literal(node["predicate"])]
        for role, value in sorted(node["roles"].items()):
            lines.append(pad + "  Role " + literal(role) + ":")
            lines.extend(expression(value, indent + 4))
        return lines
    if kind == "item_reference":
        return [pad + "Reference to earlier item: " + literal(node["id"])]
    if kind == "quantity":
        return [pad + "Quantity: " + literal(node["value"]) + " " + literal(node["unit"])]
    if kind == "concept":
        return [pad + "Concept: " + literal(node["value"])]
    if kind == "event_description":
        return [pad + "Event description satisfying:"] + expression(node["satisfies"], indent + 2)
    if kind == "observation_act_description":
        return ([pad + "Observation-act description",
                 pad + "  Observer: " + literal(node["observer"]),
                 pad + "  Observation scope: " + (literal(node["scope"]) if "scope" in node else "not specified"),
                 pad + "  Observed event description:"] + expression(node["observed"], indent + 4))
    if kind == "causal_relation":
        return ([pad + "Causal relation (as attributed, not independently established)",
                 pad + "  Cause:"] + expression(node["cause"], indent + 4)
                + [pad + "  Effect:"] + expression(node["effect"], indent + 4))
    raise ValueError("unsupported presentation node")


def render(value, batch=False):
    """Return UTF-8 bytes; explanatory text, not a reversible serialization."""
    targets = value if batch else [value]
    if not isinstance(targets, list) or not 1 <= len(targets) <= 100:
        raise ValueError("target count")
    for target in targets:
        validate_run002_target(target)
    canonical(value)  # Reject values not representable in canonical UTF-8 JSON.
    lines = ["NOEMA semantic inspection / 0.1",
             "Explanatory, noncanonical rendering. Attributed content is not verified truth.",
             "Quoted atoms are source labels, not inferred meanings; missing fields remain unspecified."]
    for index, target in enumerate(targets, 1):
        lines.extend(["", f"Target {index}: " + literal(target["profile"]),
                      "Participants: " + ", ".join(literal(x) for x in target["participants"])])
        for record in target["records"]:
            lines.extend(["", ("Assertion" if record["type"] == "assertion" else "Open item")
                          + " " + literal(record["item"]),
                          "  Speaker: " + literal(record["speaker"]),
                          "  Author: " + literal(record["author"]),
                          "  Act ID: " + literal(record["act_id"])])
            if record["type"] == "assertion":
                lines.append("  Completeness: " + (literal(record["complete"]) if "complete" in record else "not specified"))
            else:
                lines.extend(["  Truth alternatives: " + literal(record["truth_alternatives"]),
                              "  Preferred alternative: " + (literal(record["preferred_alternative"])
                              if record["preferred_alternative"] is not None else "none specified (null)")])
            lines.extend(["  Content:", *expression(record["content"], 4)])
    raw = ("\n".join(lines) + "\n").encode("utf-8")
    if len(raw) > MAX_RENDER_BYTES:
        raise ValueError("render output limit")
    return raw
