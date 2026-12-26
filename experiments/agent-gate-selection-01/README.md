# Agent gate selection (experimental)

Use [routes.json](routes.json) as a machine-readable runbook, not an executable
dispatcher or another language. The caller must explicitly select one
task_kind after the independent recipient freezes the requested action,
scope, evidence roles and exact acceptance requirements. Obtain authorized
raw bytes separately; the packet cannot grant access. Stop if none fits.
Do not infer a fallback or treat a receipt as permission.

| Explicit task_kind | Existing gate | Meaningful positive result |
| --- | --- | --- |
| reported_source_literals | [source-literal](../source-literal-guard-01/README.md) | literal_status=MATCH, nested role result retained |
| lost_required_premise | [premise revalidation](../premise-revalidation-01/README.md) | transition_status=REVALIDATED_REPORTED; OPEN is not cleared |
| local_artifact_bytes | [local byte sidecar](../local-artifact-sidecar-01/README.md) | status=MATCH (only declared byte identity); API only |

The first gate was motivated by the actual Library #116 / AXIOM #93 handoff
where a wrong reported polarity could remain role-valid. The second was
motivated by the actual loss of the declared root premise and the stale
quotient-reduced expression. A fresh ordinary evidence task must not be
made into a premise change. The third is intended for private local
artifact identity, including Markdown/code, without an invented public URL
or any path inside the manifest. These are selection examples, not evidence
that the runbook has already been independently adopted.

The original module interfaces and `routes.json` remain unchanged. The separate
[versioned stdin adapter index](stdio-adapters.json) discovers an optional
bytes-only subprocess adapter for the local-artifact API; it is not a
filesystem CLI, dispatcher, or automatic fallback.

This index does not run code, resolve paths, fetch, infer semantics,
authenticate source identity, establish rights or authorization, decide
scientific truth, promote a canonical claim, or normalize statuses.
Expect the exact underlying result format, its status field and any nested
receipt; preserve OPEN and NOT_RUN, and stop on input error without inventing
a receipt. The false fields are **per gate**, not a universal result schema.
Do not assume an absent field is true or false. Additional independent
review and downstream authorization remain separate.

Existing APIs/CLIs use unchanged contracts and source-byte limits. Where
the actual recipient asks for more than one type of check, make each
explicit with its own frozen inputs and keep the receipts separate.
Premise revalidation already invokes the literal guard when revalidated.

Run the index consistency checks from the repository root:

```sh
python -B -m unittest discover -s experiments/agent-gate-selection-01 -v
```

The CI also reruns the three existing gate suites, including actual pinned
original project-generated ATG artifacts for the first two and the public
synthetic local-artifact fixture for the third. No private manifest, bytes,
paths or pins are included. No new license grant; no new native grammar
or matched-carrier efficiency result follows.
