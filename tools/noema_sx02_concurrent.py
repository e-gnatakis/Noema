"""Experimental causal event-DAG merge for disconnected NOEMA histories."""
from __future__ import annotations
from copy import deepcopy
import re
from typing import Any

EVENT_ID = re.compile(r"^[A-Za-z][A-Za-z0-9_.:-]{0,127}$")
MUTATIONS = {"revise", "retract", "resolve"}

class ConcurrentHistoryError(ValueError):
    pass

def validate_event_dag(history: dict) -> dict[str, dict]:
    """Validate a self-contained event DAG and index events by stable ID."""
    if not isinstance(history, dict) or history.get("schema") != "NOEMA-CONTEXT-EVENTS/0.1":
        raise ConcurrentHistoryError("history must use NOEMA-CONTEXT-EVENTS/0.1")
    if not isinstance(history.get("context"), str) or not history["context"]:
        raise ConcurrentHistoryError("history requires a non-empty context")
    events = history.get("events")
    if not isinstance(events, list):
        raise ConcurrentHistoryError("history events must be a list")
    indexed = {}
    for event in events:
        if not isinstance(event, dict):
            raise ConcurrentHistoryError("events must be objects")
        eid = event.get("event_id")
        if not isinstance(eid, str) or not EVENT_ID.fullmatch(eid):
            raise ConcurrentHistoryError("event_id must be an explicit valid identifier")
        if eid in indexed:
            if indexed[eid] != event:
                raise ConcurrentHistoryError(f"duplicate event_id {eid} has different payloads")
            raise ConcurrentHistoryError(f"duplicate event_id {eid} appears twice in one history")
        parents = event.get("parents")
        if (not isinstance(parents, list) or any(not isinstance(p, str) for p in parents)
                or len(parents) != len(set(parents))):
            raise ConcurrentHistoryError(f"event {eid} parents must be unique string IDs")
        if eid in parents:
            raise ConcurrentHistoryError(f"event {eid} cannot parent itself")
        if not isinstance(event.get("kind"), str) or not event["kind"]:
            raise ConcurrentHistoryError(f"event {eid} requires a kind")
        if not isinstance(event.get("item"), str) or not event["item"]:
            raise ConcurrentHistoryError(f"event {eid} requires an item identifier")
        if not isinstance(event.get("actor"), str) or not event["actor"]:
            raise ConcurrentHistoryError(f"event {eid} requires an actor")
        if not isinstance(event.get("source_act"), str) or not event["source_act"]:
            raise ConcurrentHistoryError(f"event {eid} requires source_act provenance")
        if not isinstance(event.get("payload"), dict):
            raise ConcurrentHistoryError(f"event {eid} payload must be an object")
        indexed[eid] = event
    for eid, event in indexed.items():
        missing = [p for p in event["parents"] if p not in indexed]
        if missing:
            raise ConcurrentHistoryError(f"event {eid} has missing parents: {missing}")
    state = {}
    def visit(eid):
        mark = state.get(eid, 0)
        if mark == 1:
            raise ConcurrentHistoryError("event parent graph contains a cycle")
        if mark == 2:
            return
        state[eid] = 1
        for parent in indexed[eid]["parents"]:
            visit(parent)
        state[eid] = 2
    for eid in indexed:
        visit(eid)
    return indexed

def _ancestors(eid: str, indexed: dict[str, dict]) -> set[str]:
    found, stack = set(), list(indexed[eid]["parents"])
    while stack:
        current = stack.pop()
        if current not in found:
            found.add(current)
            stack.extend(indexed[current]["parents"])
    return found

def merge_concurrent_histories(left: dict, right: dict) -> dict[str, Any]:
    """Union validated DAGs; deduplicate exact replay and expose concurrency."""
    left_events, right_events = validate_event_dag(left), validate_event_dag(right)
    if left["context"] != right["context"]:
        raise ConcurrentHistoryError("cannot merge histories from different contexts")
    merged = deepcopy(left_events)
    duplicate_ids = []
    for eid, event in right_events.items():
        if eid in merged:
            if merged[eid] != event:
                raise ConcurrentHistoryError(f"event_id collision with different payload: {eid}")
            duplicate_ids.append(eid)
        else:
            merged[eid] = deepcopy(event)
    combined = {"schema": "NOEMA-CONTEXT-EVENTS/0.1",
                "context": left["context"], "events": list(merged.values())}
    merged = validate_event_dag(combined)
    ancestors = {eid: _ancestors(eid, merged) for eid in merged}
    remaining, emitted = set(merged), []
    while remaining:
        ready = sorted(eid for eid in remaining
                       if set(merged[eid]["parents"]).issubset(emitted))
        if not ready:
            raise ConcurrentHistoryError("event parent graph cannot be topologically ordered")
        emitted.extend(ready)
        remaining.difference_update(ready)
    concurrent = []
    ids = sorted(merged)
    for i, first_id in enumerate(ids):
        first = merged[first_id]
        for second_id in ids[i + 1:]:
            second = merged[second_id]
            if first["item"] != second["item"]:
                continue
            if first_id in ancestors[second_id] or second_id in ancestors[first_id]:
                continue
            if first["kind"] in MUTATIONS or second["kind"] in MUTATIONS:
                concurrent.append({"item": first["item"], "events": [first_id, second_id],
                                   "kinds": [first["kind"], second["kind"]]})
    return {
        "schema": "NOEMA-CONTEXT-EVENT-MERGE/0.1",
        "context": left["context"],
        "status": "requires_explicit_resolution" if concurrent else "merged_event_dag",
        "automatic_resolution": False,
        "ordering_basis": "explicit_parent_ancestry_only",
        "events": [deepcopy(merged[eid]) for eid in emitted],
        "duplicate_event_ids": sorted(duplicate_ids),
        "concurrent_mutations": concurrent,
        "commitments_merged": False,
        "item_state_materialized": False,
    }
