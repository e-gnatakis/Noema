"""Experimental causal event-DAG merge and participant-controlled resolutions."""
from __future__ import annotations
from copy import deepcopy
import re
from typing import Any

EVENT_ID = re.compile(r"^[A-Za-z][A-Za-z0-9_.:-]{0,127}$")
MUTATIONS = {"revise", "retract"}

class ConcurrentHistoryError(ValueError):
    """Raised when a causal event history or resolution record is malformed."""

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
        for field in ("kind", "item", "actor", "source_act"):
            if not isinstance(event.get(field), str) or not event[field]:
                raise ConcurrentHistoryError(f"event {eid} requires {field}")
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

def _concurrent_mutations(indexed: dict[str, dict]) -> list[dict]:
    ancestors = {eid: _ancestors(eid, indexed) for eid in indexed}
    result, ids = [], sorted(indexed)
    for i, first_id in enumerate(ids):
        first = indexed[first_id]
        if first["kind"] not in MUTATIONS:
            continue
        for second_id in ids[i + 1:]:
            second = indexed[second_id]
            if second["kind"] not in MUTATIONS or first["item"] != second["item"]:
                continue
            if first_id in ancestors[second_id] or second_id in ancestors[first_id]:
                continue
            result.append({"item": first["item"], "events": [first_id, second_id],
                           "kinds": [first["kind"], second["kind"]]})
    return result

def _evaluate_resolutions(indexed: dict[str, dict], conflicts: list[dict]) -> list[dict]:
    """Evaluate explicit proposals and separate participant acceptance events."""
    ancestors = {eid: _ancestors(eid, indexed) for eid in indexed}
    conflict_pairs = {frozenset(c["events"]): c for c in conflicts}
    proposals = {}
    for eid, event in indexed.items():
        if event["kind"] != "resolve":
            continue
        spec = event["payload"].get("resolution")
        if not isinstance(spec, dict) or spec.get("schema") != "NOEMA-CONFLICT-RESOLUTION/0.1":
            raise ConcurrentHistoryError(f"resolution event {eid} requires NOEMA-CONFLICT-RESOLUTION/0.1 payload")
        targets, required = spec.get("conflict_event_ids"), spec.get("required_participants")
        decision, selected = spec.get("decision"), spec.get("selected_event_ids")
        if (not isinstance(targets, list) or len(targets) < 2
                or any(not isinstance(x, str) for x in targets) or len(targets) != len(set(targets))):
            raise ConcurrentHistoryError(f"resolution {eid} requires at least two unique conflict_event_ids")
        if (not isinstance(required, list) or not required
                or any(not isinstance(x, str) or not x for x in required)
                or len(required) != len(set(required))):
            raise ConcurrentHistoryError(f"resolution {eid} requires unique required_participants")
        if event["actor"] not in required:
            raise ConcurrentHistoryError(f"resolution proposer {eid} must be in required_participants")
        if not isinstance(decision, str) or decision not in {"select_one", "preserve_all", "reject_all", "defer"}:
            raise ConcurrentHistoryError(f"resolution {eid} has unsupported decision")
        if not isinstance(selected, list) or any(not isinstance(x, str) for x in selected):
            raise ConcurrentHistoryError(f"resolution {eid} selected_event_ids must be a list")
        if len(selected) != len(set(selected)) or not set(selected).issubset(targets):
            raise ConcurrentHistoryError(f"resolution {eid} selects invalid or duplicate event IDs")
        if decision == "select_one" and len(selected) != 1:
            raise ConcurrentHistoryError(f"resolution {eid} select_one requires exactly one selected event")
        if decision == "preserve_all" and set(selected) != set(targets):
            raise ConcurrentHistoryError(f"resolution {eid} preserve_all must select every conflict event")
        if decision in {"reject_all", "defer"} and selected:
            raise ConcurrentHistoryError(f"resolution {eid} decision {decision} must select no events")
        for target in targets:
            if target not in indexed or target not in ancestors[eid]:
                raise ConcurrentHistoryError(f"resolution {eid} must causally descend from every conflict event")
            target_event = indexed[target]
            if target_event["item"] != event["item"] or target_event["kind"] not in MUTATIONS:
                raise ConcurrentHistoryError(f"resolution {eid} targets an event outside its item's mutation history")
        target_pairs = {frozenset((a, other)) for i, a in enumerate(targets) for other in targets[i+1:]}
        if not target_pairs or not target_pairs.issubset(conflict_pairs):
            raise ConcurrentHistoryError(f"resolution {eid} must target a set of mutually concurrent mutations")
        proposals[eid] = {
            "event_id": eid, "item": event["item"], "proposer": event["actor"],
            "conflict_event_ids": sorted(targets), "decision": decision,
            "selected_event_ids": sorted(selected),
            "required_participants": sorted(required), "accepted_by": [],
            "status": "pending",
        }
    for eid, event in indexed.items():
        if event["kind"] != "accept_resolution":
            continue
        resolution_id = event["payload"].get("resolution_event_id")
        if not isinstance(resolution_id, str):
            raise ConcurrentHistoryError(f"acceptance {eid} requires a string resolution_event_id")
        proposal = proposals.get(resolution_id)
        if proposal is None:
            raise ConcurrentHistoryError(f"acceptance {eid} references an unknown resolution proposal")
        if event["item"] != proposal["item"] or resolution_id not in ancestors[eid]:
            raise ConcurrentHistoryError(f"acceptance {eid} must descend from its resolution proposal on the same item")
        if not set(proposal["conflict_event_ids"]).issubset(ancestors[eid]):
            raise ConcurrentHistoryError(f"acceptance {eid} must descend from every conflict event")
        if event["actor"] not in proposal["required_participants"]:
            raise ConcurrentHistoryError(f"acceptance {eid} actor is not a required participant")
        if event["payload"].get("decision") != proposal["decision"]:
            raise ConcurrentHistoryError(f"acceptance {eid} does not accept the proposed decision")
        if event["actor"] in proposal["accepted_by"]:
            raise ConcurrentHistoryError(f"participant {event['actor']} accepted resolution {resolution_id} more than once")
        proposal["accepted_by"].append(event["actor"])
    for proposal in proposals.values():
        proposal["accepted_by"].sort()
        if set(proposal["accepted_by"]) == set(proposal["required_participants"]):
            proposal["status"] = "accepted"
    accepted = [p for p in proposals.values() if p["status"] == "accepted"]
    for i, first in enumerate(accepted):
        for second in accepted[i+1:]:
            overlap = set(first["conflict_event_ids"]) & set(second["conflict_event_ids"])
            if overlap and (first["decision"], first["selected_event_ids"]) != (second["decision"], second["selected_event_ids"]):
                first["status"] = second["status"] = "contested"
    return sorted(proposals.values(), key=lambda p: p["event_id"])

def merge_concurrent_histories(left: dict, right: dict) -> dict[str, Any]:
    """Union validated DAGs; deduplicate exact replay and expose unresolved conflict."""
    left_events, right_events = validate_event_dag(left), validate_event_dag(right)
    if left["context"] != right["context"]:
        raise ConcurrentHistoryError("cannot merge histories from different contexts")
    merged, duplicate_ids = deepcopy(left_events), []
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
    remaining, emitted = set(merged), []
    while remaining:
        ready = sorted(eid for eid in remaining
                       if set(merged[eid]["parents"]).issubset(emitted))
        if not ready:
            raise ConcurrentHistoryError("event parent graph cannot be topologically ordered")
        emitted.extend(ready)
        remaining.difference_update(ready)
    conflicts = _concurrent_mutations(merged)
    resolutions = _evaluate_resolutions(merged, conflicts)
    accepted = [p for p in resolutions if p["status"] == "accepted"]
    contested = [p for p in resolutions if p["status"] == "contested"]
    resolved_pairs = set()
    for proposal in accepted:
        if proposal["decision"] == "defer":
            continue
        if not any(set(proposal["conflict_event_ids"]) & set(other["conflict_event_ids"])
                   and other["status"] == "contested" for other in resolutions):
            ids = proposal["conflict_event_ids"]
            resolved_pairs.update(frozenset((a, other)) for i, a in enumerate(ids) for other in ids[i+1:])
    unresolved = [c for c in conflicts if frozenset(c["events"]) not in resolved_pairs]
    return {
        "schema": "NOEMA-CONTEXT-EVENT-MERGE/0.1",
        "context": left["context"],
        "status": "requires_explicit_resolution" if unresolved or contested else "merged_event_dag",
        "automatic_resolution": False,
        "ordering_basis": "explicit_parent_ancestry_only",
        "events": [deepcopy(merged[eid]) for eid in emitted],
        "duplicate_event_ids": sorted(duplicate_ids),
        "concurrent_mutations": conflicts,
        "resolutions": resolutions,
        "unresolved_concurrent_mutations": unresolved,
        "commitments_merged": False,
        "item_state_materialized": False,
    }
