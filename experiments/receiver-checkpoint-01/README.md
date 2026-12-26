# Receiver checkpoint recovery (isolated experiment)

The [receiver-current acceptance control](../cold-resumer-01/README.md)
preserves history and accepted-request fingerprints in one in-memory
transaction. It deliberately does not persist or restore them. A cold
process initialized only with its original heads and frozen requests does
not know which requests have already been recorded.

This separate small experiment checks the boundary using the same actual
public ATG evidence and exact unchanged receiver. It is not a production
persistence service, a detected production bug, a native grammar, signature,
authorization mechanism, registry writer or dispatcher.

## Explicit trust and recovery boundary

The snapshot is exact sorted compact ASCII JSON without a trailing LF.
It has an experimental local profile, initial-head and frozen-request
digests, current per-claim heads, and ordered accepted history. The caller
must supply the original authoritative initial heads and frozen request
constraints, plus the independently trusted **current raw snapshot SHA-256**.
The raw snapshot cannot choose its own trusted digest. Neither the exporter
nor importer reads/writes files, resolves locations, automatically shares
snapshot identifiers, selects a checkpoint, restarts an unknown state or
establishes any authority. External secure persistence, atomic save/commit,
rollback prevention and selecting the authoritative current digest remain
the embedding caller's responsibility.

Recovery verifies strict/canonical JSON, exact bounded shapes, both
external context pins, each previously accepted request against frozen
claim/expected-head metadata, unique accepted request IDs, the ordered
per-claim successor chain and each successor digest. The recorded current
heads must equal the reconstructed heads. The accepted-request journal is
reconstructed deterministically from the ordered history, not redundantly
stored in the snapshot; export rejects an inconsistent existing journal.
Fingerprint and past evidence-result digests are retained exactly, not
reauthenticated or rerun. No claim follows about a malicious/self-consistent
snapshot whose digest was also substituted in the external trust store.
An old valid snapshot with its **own** explicitly trusted old digest can
restore historical state; it is not automatically recognized as current.

Bounds: 64 KiB snapshot, up to 16 known claim heads, 64 frozen requests and
64 history records. Restore constructs a new isolated guarded receiver and
its state in memory; diagnostic checker-call count restarts at zero.
Subsequent submissions use the unchanged receiver logic and evidence gates.
No durable, multiprocess/concurrent checkpointing or cryptographic source
authentication claim.

## Actual public fixture and controls

The A and B records, historical A2 receipt and evidence remain exactly those
from the [cold-resumer fixture](../cold-resumer-01/README.md). Two genuine
fixture deliveries (A via existing native codec, B via the existing test-only
positional representation) record A/B. The live receiver rejects stale A2
and treats exact duplicate A1 as a no-op. Two separate un-restored cold
controls, each re-seeded only with initial heads, record stale A2 or duplicate
A1 again. These are isolated failure controls, not additional actual research
tasks or comparative language trials.

Observed local snapshots:

| Fixture snapshot | Bytes | SHA-256 |
| --- | ---: | --- |
| A only | 891 | `da2cf53ddb81f0bdda1c0e3fb14a2b90b6183f9161d042528c9d70c9aaae7f43` |
| A and B | 1367 | `b8fd58dcd6d432f6d54cc3ed35a90186655c402e0b23b64ea18cb70c8fa7a4c8` |

Exact current restoration reconstructed both active heads, two ordered
history records and two accepted-request journal entries; re-export was
byte-identical. Subsequent stale A2 refused, exact A1 and B1 duplicates were
no-ops, altered duplicate bytes refused, and unknown destination head did not
advance. There were zero new evidence-check calls or state writes on these
post-restore refusal/no-op paths.

Negative controls independently test:
- Missing expected current digest, older raw checkpoint against the trusted
  current digest, mutated raw bytes, and noncanonical serialization.
- Separately pinned malformed fixture snapshots: partial history with
  claimed current heads, wrong successor digest, repeated accepted ID.
- Wrong independent initial-head and frozen-request contexts.
- Unguarded receiver export and missing journal entry export.

The separate malformed-snapshot pins are deliberate structural controls,
not a method for trusting an unverified snapshot. Identical semantic
results across the existing carriers are not a transport-quality, token or
language superiority claim. No new matched-agent trial or benchmark count.

## Run

Use the exact original public project-generated AXIOM merged
`42c5bb3ed5c2951b4b512cdc5416faf65612e0da`
[e2 metadata](https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/source-metadata.json)
and [e3 report](https://github.com/e-gnatakis/AXIOM/blob/42c5bb3ed5c2951b4b512cdc5416faf65612e0da/research/atg-unit-distance-bridge/report.json);
the unchanged fixture validates exact raw evidence pins. From repository root:

```sh
NOEMA_RECEIVER_CHECKPOINT_SOURCE_DIR=SOURCE_DIRECTORY python -B -m unittest discover -s experiments/receiver-checkpoint-01 -v
```

All existing receiver/current, premise, literal and role suites remain
unchanged and run in the workflow. No private research, third-party raw
source or new license grant is included. This is local state consistency,
not proof, scientific truth, permission or canonical promotion.
