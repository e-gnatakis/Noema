"""Non-destructive merge analysis for NOEMA-CONTEXT/0.1 registries.

This module produces a merge plan, not a merged authoritative registry.
Independent event sequences remain separate because local sequence numbers do
not establish a causal order across sources.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from tools.noema_sx02_context import ContextIntegrityError, validate_context_registry


def plan_context_merge(
    left: dict,
    right: dict,
    participants: list[str],
    left_source: str = "left",
    right_source: str = "right",
) -> dict[str, Any]:
    """Compare two versioned registries without mutating or flattening history."""
    if not isinstance(left_source, str) or not left_source or left_source == right_source:
        raise ContextIntegrityError("merge sources must have distinct non-empty identifiers")
    if not isinstance(right_source, str) or not right_source:
        raise ContextIntegrityError("merge sources must have distinct non-empty identifiers")
    if not isinstance(left, dict) or not isinstance(right, dict):
        raise ContextIntegrityError("merge inputs must be registry objects")
    if left.get("schema") != "NOEMA-CONTEXT/0.1" or right.get("schema") != "NOEMA-CONTEXT/0.1":
        raise ContextIntegrityError("merge requires two versioned NOEMA-CONTEXT/0.1 registries")
    if left.get("context") != right.get("context"):
        raise ContextIntegrityError("cannot merge registries from different contexts")

    context = left["context"]
    validate_context_registry(left, context, participants)
    validate_context_registry(right, context, participants)

    left_items, right_items = left["items"], right["items"]
    left_acts, right_acts = left["acts"], right["acts"]
    item_analysis: dict[str, list] = {
        "disjoint": [],
        "shared_same_origin_same_history": [],
        "shared_same_origin_divergent_history": [],
        "identity_collision": [],
    }

    for item in sorted(set(left_items) | set(right_items)):
        if item not in left_items or item not in right_items:
            item_analysis["disjoint"].append({
                "item": item,
                "present_in": [left_source if item in left_items else right_source],
            })
            continue

        lm, rm = left_items[item], right_items[item]
        origin_equal = lm == rm and left_acts.get(lm["source_act"]) == right_acts.get(rm["source_act"])
        if not origin_equal:
            item_analysis["identity_collision"].append({
                "item": item,
                "left_origin": deepcopy(lm),
                "right_origin": deepcopy(rm),
                "left_source_act": deepcopy(left_acts[lm["source_act"]]),
                "right_source_act": deepcopy(right_acts[rm["source_act"]]),
            })
            continue

        left_events = [e for e in left["events"] if e["item"] == item]
        right_events = [e for e in right["events"] if e["item"] == item]
        if left_events == right_events:
            item_analysis["shared_same_origin_same_history"].append(item)
        else:
            item_analysis["shared_same_origin_divergent_history"].append({
                "item": item,
                "left_versions_and_events": deepcopy(left_events),
                "right_versions_and_events": deepcopy(right_events),
            })

    act_id_collisions = []
    for aid in sorted(set(left_acts) & set(right_acts)):
        if left_acts[aid] != right_acts[aid]:
            act_id_collisions.append({
                "act_id": aid,
                "left_record": deepcopy(left_acts[aid]),
                "right_record": deepcopy(right_acts[aid]),
            })

    commitment_divergences = []
    commitment_coverage_gaps = []
    commitment_observations = []
    for source, registry in ((left_source, left), (right_source, right)):
        for owner, refs in sorted(registry["commitments"].items()):
            commitment_observations.append({
                "source": source,
                "participant": owner,
                "items": list(refs),
            })

    owners = sorted(set(left["commitments"]) | set(right["commitments"]))
    for owner in owners:
        left_has = owner in left["commitments"]
        right_has = owner in right["commitments"]
        lrefs = left["commitments"].get(owner)
        rrefs = right["commitments"].get(owner)
        if left_has != right_has:
            commitment_coverage_gaps.append({
                "participant": owner,
                "observed_in": [left_source if left_has else right_source],
                "missing_from": [right_source if left_has else left_source],
            })
        elif set(lrefs) != set(rrefs):
            commitment_divergences.append({
                "participant": owner,
                "left_items": list(lrefs),
                "right_items": list(rrefs),
            })

    has_collisions = bool(
        item_analysis["identity_collision"] or act_id_collisions
        or item_analysis["shared_same_origin_divergent_history"]
        or commitment_divergences or commitment_coverage_gaps
    )
    return {
        "schema": "NOEMA-CONTEXT-MERGE-PLAN/0.1",
        "context": context,
        "status": "requires_explicit_resolution" if has_collisions else "non_destructive_plan",
        "automatic_resolution": False,
        "event_ordering": "source_local_only; no cross-source causal order inferred",
        "sources": [
            {
                "id": left_source,
                "events": deepcopy(left["events"]),
            },
            {
                "id": right_source,
                "events": deepcopy(right["events"]),
            },
        ],
        "items": item_analysis,
        "act_id_collisions": act_id_collisions,
        "commitment_observations": commitment_observations,
        "commitment_divergences": commitment_divergences,
        "commitment_coverage_gaps": commitment_coverage_gaps,
    }
