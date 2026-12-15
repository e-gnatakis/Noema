# NOEMA-CONTEXT-EVENTS/0.1 — Concurrent history and causal merge

**Status:** experimental protocol candidate; not a ratified NOEMA standard.

This is a separate envelope from NOEMA-CONTEXT/0.1. Its explicit event identities and parent edges are not inferred from old source-local sequence numbers.

## Event envelope

A history contains `schema` (`NOEMA-CONTEXT-EVENTS/0.1`), a non-empty `context`, and an `events` array. Each event requires an explicit stable `event_id`, unique `parents`, non-empty `kind`, `item`, `actor`, `source_act`, and object `payload`.

No timestamp, array position, lexical ID order, or source-local sequence establishes causality. A directed parent path establishes happened-before. Two events are concurrent when neither is an ancestor of the other.

## Merge behavior

`merge_concurrent_histories` validates both self-contained DAGs and requires the same context. It rejects duplicate IDs within one branch, missing parents, self-parent edges, cycles, and same-ID/different-content collisions. Exact replay of the same event across branches is deduplicated idempotently. The union is emitted in deterministic topological order; lexical ordering only stabilizes currently-ready nodes and does not claim causal precedence. Concurrent mutations to the same item are retained and reported. No winner is selected, commitments are not merged, and item state is not materialized.

Each submitted branch must contain its own parents. Stable IDs are supplied by participants; this implementation does not allocate or cryptographically authenticate them. `source_act` is provenance metadata, not proof of real-world authorship. Payloads are not yet checked against the full NOEMA-SX semantic contract. Concurrent mutation detection is item-level and conservative; it does not determine semantic compatibility. Retraction scope, authorization, signatures, consensus, and participant-controlled resolution remain open.

The output is a deterministic union event DAG with explicit unresolved concurrency, not evidence that participants have agreed on a single current truth.


## Participant-controlled resolution extension

The companion [NOEMA-CONFLICT-RESOLUTION/0.1 contract](NOEMA-CONFLICT-RESOLUTION-0.1.md) defines proposal and per-participant acceptance events. The merge evaluator preserves the original mutation records, keeps partial proposals pending, marks overlapping incompatible accepted proposals contested, and leaves accepted `defer` decisions unresolved. The extension records asserted participant identifiers only; it does not authenticate them.
