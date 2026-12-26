# NOEMA-CONTEXT-MERGE-PLAN/0.1 — Non-destructive merge analysis

**Status:** experimental analysis contract; not a ratified merge protocol.

The merge planner compares two independently validated `NOEMA-CONTEXT/0.1` registries belonging to the same context. It produces a diagnostic plan only. It does not emit a merged authoritative registry, rewrite IDs, reconcile participant state, or choose a preferred version.

## Why histories remain separate

Each registry's `seq` values order events only inside that registry. Two histories can both contain event 1 and event 2 without either event 2 preceding the other. The planner therefore preserves each source's original event list in a separate source branch and explicitly declines to infer cross-source causal order.

Concatenating the lists and renumbering them would create an ordering claim unsupported by the input data.

## Analysis categories

For item IDs, the planner reports:

- `disjoint`: the item exists in only one source;
- `shared_same_origin_same_history`: immutable origin metadata, origin source record, and item event history match;
- `shared_same_origin_divergent_history`: origin matches but the source-local histories differ; both histories are retained separately;
- `identity_collision`: the same item ID refers to different origin metadata or different origin source records; both origin records are retained in the report.

It separately reports:

- act-ID collisions where one act identifier refers to different source records;
- participant commitment observations, preserving source and participant labels;
- commitment divergences where the same participant has different local item sets in the two sources;
- commitment coverage gaps where one source has no observation for a participant present in the other source. Missing data is not interpreted as an empty commitment set.

Commitments are observations, not a union. A participant's state in one source does not overwrite or automatically combine with that participant's state in another source.

## Output and resolution status

The output uses `NOEMA-CONTEXT-MERGE-PLAN/0.1` and includes:

- both source IDs and their unchanged event arrays;
- item comparison categories;
- source-linked collision records;
- source-separated participant commitment observations;
- an explicit `automatic_resolution: false` marker.

A plan is `non_destructive_plan` only when there are no item-origin collisions, divergent histories for shared items, act-ID collisions, or commitment divergences or commitment coverage gaps. Otherwise it is `requires_explicit_resolution`.

Even a non-destructive plan is not a merged registry. A future protocol must define stable event identity, causal ancestry or concurrency, ID allocation/namespacing, and an explicit resolution operation before materializing a shared registry.

## Current limitations

- Both inputs must be valid, versioned `NOEMA-CONTEXT/0.1` registries for the same context.
- Legacy/unverified registries are rejected.
- The planner does not infer causality, clocks, or event identity beyond the supplied source-local records.
- It does not automatically merge or rewrite colliding IDs.
- It does not decide whether a retraction in one branch should affect another branch.
- It does not merge participant commitments or infer missing commitment observations as empty state.
- It is deterministic analysis of supplied structures, not a distributed consensus protocol or cryptographic authenticity mechanism.

Tests establish only the cases exercised by the current fixtures. They do not establish correctness under arbitrary concurrent distributed histories.
