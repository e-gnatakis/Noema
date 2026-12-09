"""Controlled representation comparison: a small directed relational structure.

This is a serialization/reconstruction experiment, not a cognitive-performance test.
"""
from __future__ import annotations

from dataclasses import dataclass
import re


_NODE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


@dataclass(frozen=True, order=True)
class Edge:
    source: str
    target: str


@dataclass(frozen=True)
class Situation:
    nodes: frozenset[str]
    edges: frozenset[Edge]
    cycle_order: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.nodes:
            raise ValueError("a situation must contain at least one node")
        if any(not _NODE.fullmatch(node) for node in self.nodes):
            raise ValueError("node identifiers must be simple ASCII identifiers")
        if any(edge.source not in self.nodes or edge.target not in self.nodes
               for edge in self.edges):
            raise ValueError("every edge endpoint must be a declared node")
        if self.cycle_order:
            if len(self.cycle_order) < 2 or set(self.cycle_order) != set(self.nodes):
                raise ValueError("cycle_order must contain every node exactly once")
            if len(self.cycle_order) != len(set(self.cycle_order)):
                raise ValueError("cycle_order cannot repeat nodes")

    def canonical(self) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
        return tuple(sorted(self.nodes)), tuple(
            (edge.source, edge.target) for edge in sorted(self.edges)
        )


def _parse_nodes(text: str) -> frozenset[str]:
    nodes = frozenset(part.strip() for part in text.split(",") if part.strip())
    if not nodes or any(not _NODE.fullmatch(node) for node in nodes):
        raise ValueError("invalid node list")
    return nodes


def encode_sequence(value: Situation) -> str:
    lines = ["V: " + ",".join(sorted(value.nodes))]
    lines.extend(f"{edge.source} links {edge.target}" for edge in sorted(value.edges))
    return "\n".join(lines)


def decode_sequence(source: str) -> Situation:
    lines = [line.strip() for line in source.splitlines() if line.strip()]
    if not lines or not lines[0].startswith("V: "):
        raise ValueError("sequence must begin with a V: node declaration")
    nodes = _parse_nodes(lines[0][3:])
    edges = set()
    for line in lines[1:]:
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_]*) links ([A-Za-z][A-Za-z0-9_]*)", line)
        if not match:
            raise ValueError(f"invalid sequential assertion: {line}")
        edges.add(Edge(*match.groups()))
    return Situation(nodes, frozenset(edges))


def encode_graph(value: Situation) -> str:
    lines = ["V: " + ",".join(sorted(value.nodes))]
    outgoing = {node: [] for node in value.nodes}
    for edge in value.edges:
        outgoing[edge.source].append(edge.target)
    lines.extend(
        f"{node}: {','.join(sorted(outgoing[node]))}"
        for node in sorted(value.nodes)
    )
    return "\n".join(lines)


def decode_graph(source: str) -> Situation:
    lines = [line.strip() for line in source.splitlines() if line.strip()]
    if not lines or not lines[0].startswith("V: "):
        raise ValueError("graph must begin with a V: node declaration")
    nodes = _parse_nodes(lines[0][3:])
    edges = set()
    seen_sources = set()
    for line in lines[1:]:
        if ":" not in line:
            raise ValueError(f"invalid adjacency row: {line}")
        node, targets_text = (part.strip() for part in line.split(":", 1))
        if node not in nodes or node in seen_sources:
            raise ValueError(f"unknown or duplicate adjacency source: {node}")
        seen_sources.add(node)
        if targets_text:
            for target in _parse_nodes(targets_text):
                edges.add(Edge(node, target))
    if seen_sources != set(nodes):
        raise ValueError("graph must declare one adjacency row for every node")
    return Situation(nodes, frozenset(edges))


def encode_cycle(value: Situation) -> str:
    if not value.cycle_order:
        raise ValueError("cyclic encoding requires an explicit cycle_order")
    order = value.cycle_order
    ring_edges = {
        Edge(order[index], order[(index + 1) % len(order)])
        for index in range(len(order))
    }
    if not ring_edges.issubset(value.edges):
        raise ValueError("cycle_order must describe edges present in the situation")
    chords = sorted(value.edges - ring_edges)
    chord_text = ",".join(f"{edge.source}>{edge.target}" for edge in chords)
    return (
        "ring: " + ">".join((*order, order[0])) + "\n"
        + "chords: " + chord_text
    )


def decode_cycle(source: str) -> Situation:
    lines = [line.strip() for line in source.splitlines() if line.strip()]
    if len(lines) != 2 or not lines[0].startswith("ring: ") or not lines[1].startswith("chords: "):
        raise ValueError("cyclic form requires ring and chords lines")
    path = lines[0][6:].split(">")
    if len(path) < 3 or path[0] != path[-1]:
        raise ValueError("ring must close by repeating its first node")
    order = tuple(path[:-1])
    if len(order) != len(set(order)):
        raise ValueError("ring cannot repeat an interior node")
    nodes = frozenset(order)
    edges = {
        Edge(order[index], order[(index + 1) % len(order)])
        for index in range(len(order))
    }
    chord_text = lines[1][8:]
    if chord_text:
        for item in chord_text.split(","):
            match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_]*)>([A-Za-z][A-Za-z0-9_]*)", item.strip())
            if not match:
                raise ValueError(f"invalid chord: {item}")
            edges.add(Edge(*match.groups()))
    return Situation(nodes, frozenset(edges), order)


def encode_mathematical(value: Situation) -> str:
    vertices = ",".join(sorted(value.nodes))
    pairs = ",".join(
        f"({edge.source},{edge.target})" for edge in sorted(value.edges)
    )
    return f"V={{{vertices}}}\nR={{{pairs}}}"


def decode_mathematical(source: str) -> Situation:
    match = re.fullmatch(r"\s*V=\{([^}]*)\}\s*R=\{([^}]*)\}\s*", source)
    if not match:
        raise ValueError("mathematical form must define V and R")
    nodes = _parse_nodes(match.group(1))
    edge_text = match.group(2).strip()
    edges = set()
    if edge_text:
        pattern = re.compile(r"\s*\(([A-Za-z][A-Za-z0-9_]*),([A-Za-z][A-Za-z0-9_]*)\)\s*(?:,|$)")
        position = 0
        while position < len(edge_text):
            pair = pattern.match(edge_text, position)
            if not pair:
                raise ValueError(f"invalid relation pair near: {edge_text[position:]}")
            edges.add(Edge(pair.group(1), pair.group(2)))
            position = pair.end()
    return Situation(nodes, frozenset(edges))


ENCODERS = {
    "sequential": encode_sequence,
    "graph": encode_graph,
    "cyclic": encode_cycle,
    "mathematical": encode_mathematical,
}
DECODERS = {
    "sequential": decode_sequence,
    "graph": decode_graph,
    "cyclic": decode_cycle,
    "mathematical": decode_mathematical,
}


def round_trip(value: Situation, form: str) -> Situation:
    try:
        encoder = ENCODERS[form]
        decoder = DECODERS[form]
    except KeyError as error:
        raise ValueError(f"unknown representation form: {form}") from error
    return decoder(encoder(value))
