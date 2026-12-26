# Native parallel append /0.1

Two agents may independently add records to the same conversation snapshot. Their messages are valid individually, but blindly concatenating them can still answer the same question twice, overwrite a prior correction or introduce duplicate identifiers. This optional [branch interface](SPECIFICATION.md) makes that operation explicit and rejects invalid combinations without editing either message.

Each packet binds its exact native append to the exact prior SHA-256, branch identifier and declared speaker. Every branch is independently decoded against the same prior; combined native records are checked again in the caller's explicit order. The result retains exact merged native bytes and state, ordered branch/append hashes and newly introduced record IDs. Declared speaker is not authentication; the attributed actor remains separately represented. No automatic conflict resolution, latest-wins, permission or scientific verification.

## Try a fictional local example

From the repository root:

```sh
cat > prior.sx <<'SX'
(hello NOEMA-DISCOURSE/0.4 demo a b)
(scope s1 a project demo)
(source e1 a https://example.org/report)
SX

printf '%s\n' '(claim c1 a Alice reported s1 certain (fact ready build affirm) (evidence e1))' |
  python experiments/parallel-append-01/parallel_cli.py prepare --prior-file prior.sx --branch-id first --speaker a > first.json

printf '%s\n' '(claim c2 b Bruno reported s1 certain (fact ready build deny) (evidence e1))' |
  python experiments/parallel-append-01/parallel_cli.py prepare --prior-file prior.sx --branch-id second --speaker b > second.json

python experiments/parallel-append-01/parallel_cli.py merge --prior-file prior.sx --packet-file first.json --packet-file second.json
```

The example keeps both opposing reported claims; it does not invent an explicit conflict record, resolve their disagreement or declare a winner. Changing the packet argument order changes meaningful native record order, even where both orders are valid. If individually valid branches both answer the same prior question or jointly invalidate a native constraint, the command refuses with `COMBINED_INVALID`, exit 2 and no partial ledger. It never silently reorders or retries. Existing native discourse codecs and optional guard stay independent and unchanged.

## Evidence

- Public spec frozen before implementation, commit `6e7b004e4c4a4df49f402119c67f1f3eb215dccc`.
- Independent fictional author fixture frozen at `0c7f174ef8560770874518c62c9e2b1aeff2c57d`, SHA-256 `7edd2e84e5cc212f92a669d7ae74ca8907e64b88719eab58c23718c4966e8734`: 72 exact outcomes (14 success/58 precise refusal), including native /0.4 and /0.5, exact Unicode, explicit order permutations, individually valid pairs which jointly fail, cross-branch references, bounds and malformed input. Existing native decoders independently cross-checked native syntax and reference states after expected outcome authoring.
- The five branch test groups pass, plus 128 preceding coordination/discourse/guard tests run separately. Initial test-only missing-module error was expected. Initial implementation passed all independent author cases, but a separate CLI control found it read a missing branch file before semantically rejecting a malformed prior. Fixed prior-first CLI validation. Independent review then found two additional multi-condition precedence failures: cumulative packet size masked current malformed/digest-invalid packet, and eager CLI preloading let a later unavailable file mask an earlier digest mismatch. The API now checks cumulative bounds after individual packet validation and collision checks, and CLI reads each selected packet lazily in caller order. Explicit regression controls cover both failures; all five groups pass, original expected cases unchanged.
- Deterministic offline replay of the actual [Real006](../discourse-05/real-parallel-006.md) preserved native projections from all three representations produced exactly the previous 51-record combined native wire, normalized ledger and state in the original explicit queue-then-history order. Each native envelope pair was 2,206 and 2,388 UTF-8 bytes; the combined native wire was 5,485 bytes. A separate reverse-order deterministic control preserved the different requested order and changed the merged digest. This is local implementation interoperability with the recorded prior, not an additional model trial or measured application-byte improvement.

```sh
python -m unittest discover -s experiments/parallel-append-01 -v
```

This interface provides bounded, explicit composition, not arbitrary merge, consensus, concurrency isolation, identity, release approval or general NOEMA superiority. No private research transcript is published.

## Independent Node runtime

The same exact branch envelope and failure contract are implemented in `parallel_append.mjs` using the existing independent JavaScript native /0.4 and /0.5 decoders. No Python subprocess, provider call or external dependencies in the Node runtime. The Python API and CLI, older native codecs, branch author fixture and original full guard are unchanged.

```sh
# Same arguments and input as the Python command above.
node experiments/parallel-append-01/parallel_append.mjs merge --prior-file prior.sx --packet-file first.json --packet-file second.json
node --test experiments/parallel-append-01/test_parallel_js.mjs
```

The Python exact output reference was frozen before Node code at `34bc9c38c2e13219dba53951875bf851d09e1d8e`, SHA-256 `5339ef5e607572b47d814c3c0e8e07b5a4431f42be23076be9967a65b9263ad4`. All 72 original frozen exact outcomes and three explicit corrected precedence controls matched. Extra tests include exact Unicode/scalar rejection, 30 caller-order controls, independent but jointly invalid branches, byte-exact CLI packet output, malformed UTF-8/BOM, and prior-first/lazy per-packet refusal before later missing file access. Four new Node groups and 53 preceding JS native/receipt groups passed together (57 total); previous five Python branch groups still pass and reference regeneration is byte-identical.

The Node implementation replayed the actual recorded Real006 native append projections from all three source representations. Exact merged native bytes, normalized state, packet/append hashes and ordered receipt IDs matched the original trial and subsequent Python branch replay; explicit reverse order retained the same distinct digest in both runtimes. Native projections of the positional JSON and controlled English experimental replies were prepared with the frozen Real006 representation parser, not a new free-text or JSON translator. This is a deterministic offline cross-runtime check, not another agent trial, performance gain or authority decision.
