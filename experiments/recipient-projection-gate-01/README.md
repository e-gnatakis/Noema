# Recipient projection gate (experimental)

This is a fixed **review-routing response** guard for callers already using
a closed JSON projection of reported NOEMA facts, whether their outbound
carrier was native DISCOURSE/0.1, typed JSON or controlled English. It does
not change that grammar or role gate. It does not infer a decision, validate
the science or authenticate a reviewer.

## Narrow purpose

A response can have the correct shape yet contain a stale head pin, a
different scope, or an authority flag that the requester did not stipulate.
An otherwise identical projection can belong to a different request.
An untrusted reply also cannot set its own expected contract.

This guard adds two practical boundaries to the response transport: the
coordinator independently retains the exact expected contract bytes and
digest, rather than accepting a replacement contract from the respondent,
and the reply identifies that exact request. An unchanged semantic
projection from a different request is not processed as the current
request by accident. A well-formed response with stale head pins or
changed authority flags cannot silently become a matching projection.

## Contract and reply

The coordinator freezes raw UTF-8 JSON with exactly:

    {"profile":"NOEMA-RECIPIENT-PROJECTION-CONTRACT/0.1",
     "task_id":"review-unique-01",
     "expected_projection":{}}

The empty projection above is a field illustration, **not an accepted
contract**. The actual projection contains exactly decision,
merge_authorized:false, scientific_truth_established:false, pins, and an
ordered claims list, with optional gate_context. Both the contract and reply
projection are shape checked. The exact decision value and all pin
values/types are supplied by the coordinator; the generic gate does not
infer a per-task decision rule. Known authority names in nested opaque
pin/gate context must be literal JSON false.

Each claim preserves the existing review projection fields id, actor,
mode:"reported", certainty:"certain", scope:{dimension,target}, predicate,
subject, polarity:"affirm"|"deny", and ordered HTTPS evidence URL strings.
The existing native identifier/URL/polarity validators are reused.

A new recipient reply wraps that **unchanged** projection:

    {"request":{"task_id":"review-unique-01",
                "contract_sha256":"<coordinator-issued-lowercase-sha256>"},
     "projection":{}}

Again, placeholders and the empty projection are not accepted. The
coordinator reads its own raw contract and supplies its independently
retained expected digest separately; the response cannot choose or re-pin
it. Task IDs should be distinct between requests. The digest binds exact
contract bytes, including task ID. It is not secret, signed, or evidence
that the sender executed anything; a malicious sender knowingly
re-enveloping an identical expected projection can still echo the new
reference. One-use receipt tracking, authenticated transport, independent
proof execution, truthful source interpretation and downstream
authorization remain separate coordinator responsibilities.

Typical trusted local invocation:

    python -B experiments/recipient-projection-gate-01/projection_gate.py \
      --contract /path/to/authorized-local-contract.json \
      --expected-contract-sha256 EXPECTED_SHA256 < recipient-reply.json

No path, expected digest, command or network lookup is derived from the
untrusted reply. The script reads only the explicitly selected bounded
contract file and standard input. Strict UTF-8/JSON rejects duplicate
keys, nonfinite/fractional values, excess input size/nesting, missing or
extra fields and type drift (including false/0 or true/1 equivalence).
Array order is preserved. Whitespace and object-key presentation of the
**reply** are not pinned, only exact typed semantic projection equality;
the raw **contract** is byte-pinned.

Exit 0 **BOUND_MATCH** means the request reference and exact expected
projection match; exit 2 **REFUSE** means either pin/shape/scope/authority
or exact projection failed. No successful receipt asserts
authorization_established, producer_authenticated, or truth_verified.

An explicit --legacy-audit path checks a bare historical projection
against an independently pinned audit contract, with distinct exit 3
**HISTORICAL_MATCH_UNBOUND**. This is not a request-bound acceptance and
never occurs as an automatic fallback. Historical inputs are never
normalized, repaired, relabelled as new recipient runs or silently bound
retroactively.

## Synthetic controls and limits

From the repository root with Python 3.12:

    python -B -m unittest discover -s experiments/recipient-projection-gate-01 -v

Synthetic controls demonstrate refusal of a coordinated replacement
contract+reply under the original independent digest, a stale request
reference with otherwise identical projection, stale head/pin and
source/polarity changes, literal authority/type drift, duplicate JSON,
malformed or oversized input, and accidental legacy fallback. They do
not represent actual adversarial attacks or new matched-agent trials.

An exact trusted-oracle JSON comparator with the same independent request
and contract pins can provide equivalent protection, regardless of
carrier. The new envelope adds request-reference overhead rather than
compression. A controlled-English carrier can stipulate the same reply
schema and independent reference. The candidate is a reusable application
guard with bounded diagnostics and explicit non-authority labels, not
evidence of NOEMA language superiority or token/billing savings.

Only synthetic fixtures and new original experiment code, tests and prose
are included. Existing license scope remains unchanged and no new grant
is implied. No authentication, truth, permission or canonical promotion
follows from a matching projection.

## Optional archival receipt (experimental)

The original 0.1 live gate result is deliberately unchanged. It contains
no task, contract or reply identifier: two different valid requests
produce identical successful diagnostic bytes. Saving this diagnostic
alone therefore loses the request association on restart, even though
the live gate rejects an old reply under a new contract.

Use the additive `bound_receipt.py` wrapper when keeping an archive
receipt, rather than relabelling an old diagnostic as a new receipt:

    python -B experiments/recipient-projection-gate-01/bound_receipt.py create \
      --contract authorized-contract.json \
      --expected-contract-sha256 EXPECTED_SHA256 \
      < exact-reply.json > receipt.json

In another process the caller supplies the same independently retained
contract digest, exact contract and reply bytes, and saved receipt:

    python -B experiments/recipient-projection-gate-01/bound_receipt.py verify \
      --contract authorized-contract.json \
      --expected-contract-sha256 EXPECTED_SHA256 \
      --receipt receipt.json < exact-reply.json

The new `NOEMA-BOUND-PROJECTION-RECEIPT/0.1` contains the exact task ID
and contract SHA-256, SHA-256 of the **raw** reply, and the unchanged
live gate result. Successful creation and verification print the same
deterministic sorted ASCII JSON with a trailing LF (exit 0). Verification
recomputes the original gate against the caller's independent pin and
both raw inputs, then compares the entire canonical receipt byte for
byte. It does not derive trust from the saved receipt. A changed receipt,
an old receipt for a different request, a different raw reply (even
identical semantics with changed whitespace), an invalid pin, and a
historical bare projection all refuse (exit 2, no successful output).
The wrapper has no legacy mode. Its receipt input limit is 4 KiB; the
existing gate's contract and reply limits remain unchanged. For explicit
contract/receipt files this wrapper checks the regular leaf with lstat,
no-follow/nonblocking open and before/after descriptor and leaf
identity/metadata checks. FIFO, directory and symlink leaves refuse.
This POSIX local check is not a trusted-root parent traversal guard, an
atomic archive store or a guarantee against every concurrent mutation.

This checks local consistency with the exact archived inputs, not
identity, signature, timestamp, prior execution, one-use delivery,
durable storage, rollback resistance, external verification, scientific
truth, authorization or carrier superiority. An untrusted party who
has all the correct inputs can construct the same receipt. An archive
must separately retain the original independent digest and input bytes,
and must not substitute old trusted inputs or treat a receipt as a
permission. There are no network calls, new dependencies or new
license grants.

## Optional selected CI-run routing coherence (experimental)

The fixed generic gate deliberately compares the caller's expected decision;
it does not infer a review route. For one selected GitHub Actions workflow
run, the additive Python API in `ci_routing_policy.py` checks the caller's
decision against a separately pinned raw CI-state snapshot:

    check_ci_route(reply_raw, contract_raw, expected_contract_sha256,
                   ci_state_raw=state_raw, expected_ci_state_sha256=state_pin)

The state is strict bounded JSON (4 KiB) with exactly
`profile` (`NOEMA-CI-ROUTING-STATE/0.1`), `repo`, `pr`, `head`, `run_id`,
`run_status` and `run_conclusion`. Repository name, positive safe-integer
IDs, and lowercase 40-hex head are checked. The caller selects the snapshot
and supplies both independent raw pins; the policy checks the state pin
before parsing. The generic contract's `pins` object must equal the six
state fields other than profile exactly; `gate_context` is unsupported
by this opt-in profile.

The bounded routing table is:

| run status | conclusion | derived decision |
| --- | --- | --- |
| queued or in_progress | null | WAIT_FOR_CURRENT_HEAD_CI |
| completed | failure | HOLD_CURRENT_HEAD_GATE |
| completed | success | READY_FOR_REVIEW |

Other status/conclusion pairs are refused. The existing generic checks still
apply. A generic BOUND_MATCH may appear as a nested diagnostic on an outer
REFUSE if the trusted caller chose the wrong decision or a different tuple.
Only POLICY_BOUND_MATCH is success for this extra policy; it grants no
authorization and produces no upgraded receipt. The previous generic API,
legacy behavior, and receipt bytes are unchanged.

The word CURRENT in the decision labels is a routing convention, not a
claim that the source is current: the caller must determine freshness,
source authenticity, relevant workflow(s), head, and run attempt separately.
This profile checks one reported run, not all CI, source identity,
attempt-specific uniqueness, correctness of claim content, scientific truth,
or permission to merge. A historical state can match under its own correctly
selected pins; that is not rollback prevention. Recompute the extra policy
using independently retained state, contract, and reply bytes rather than
trusting a saved generic receipt.

## Optional single-source line locator coherence (experimental)

The generic gate compares `gate_context` as opaque exact-valued data. It
does not check whether a reported claim's source locator points to the
separately intended file bytes or line range. Direct URL fragments such as
`#L2` remain outside the existing evidence URL grammar. Do not repair those
URLs or reinterpret the old gate result as a locator check.

The additive Python API in `line_locator_policy.py` runs the **unchanged**
generic request-bound check first, then checks one separately selected
source/locator state:

    check_line_locator(reply_raw, contract_raw, expected_contract_sha256,
                       locator_state_raw=locator_state_raw,
                       expected_locator_state_sha256=locator_state_pin,
                       source_raw=source_raw)

The caller independently retains the raw contract pin and the raw,
strict UTF-8 JSON locator-state pin; the received projection cannot supply
either. The separately selected state is at most 4 KiB, with exactly:

| Field | Meaning |
| --- | --- |
| `profile` | `NOEMA-LINE-LOCATOR-STATE/0.1` |
| `claim_id` | Existing native claim identifier |
| `source_url` | Existing native whole-document HTTPS evidence URL |
| `source_blob_sha1` | Lowercase 40-hex Git blob-format digest of the bytes |
| `source_sha256` | Lowercase 64-hex SHA-256 of exact source bytes |
| `line_start`, `line_end` | One-based inclusive integer range (not booleans) |
| `excerpt_sha256` | Lowercase 64-hex SHA-256 of the exact selected bytes |

The already-matching projection must contain exactly
`gate_context={"evidence_locator": {...}}` for this policy, with the
seven locator fields (all fields of the state other than profile), equal
including types to the independently pinned state. The specified claim
must exist exactly once and its evidence list must include the same
source URL. No URL nor filesystem path is opened by the policy.

`source_raw` is a caller-selected immutable `bytes` value, nonempty,
bounded to 1,000,000 bytes, and must decode as UTF-8. Both full-source
digests must agree with the state. Git blob-format SHA-1 is the hash of
`b"blob " + ASCII_decimal_byte_length + b"\0" + source_raw`; this is
an additional content-format identifier, not authentication or a substitute
for the SHA-256 pin. A source may be provided without a Git checkout.
Line boundaries are **LF bytes**, not Unicode display wrapping;
CR before LF is kept, a bare CR is not a line separator, and an
unterminated final line is valid. A terminal LF does not create an
extra empty line. At most 100 inclusive lines are permitted. Every byte
in the requested slice, including any terminal LF and CR, is hashed
without normalization or decoding/re-encoding.

Only `LOCATOR_BOUND_MATCH` is success for this opt-in locator policy.
An outer REFUSE may contain a generic BOUND_MATCH diagnostic, and an
ordinary generic receipt for the opaque projection may still reverify.
Do not treat either as locator success. The policy does not issue a
replacement receipt, disclose the excerpt text or alter the native
grammar, generic gate API, legacy mode, or archival receipt format.
Recheck with independently retained state/contract pins and the same
caller-selected source bytes, not a received diagnostic.

The synthetic source tests deliberately include a reported claim that is
not supported by the selected synthetic paragraph. The locator still
matches the exact byte range. This is intentional evidence of the
**semantic boundary**: a byte match does not establish that the text
supports the claim, that the claim is true, that the URL published those
bytes, or that the source is current, authentic, licensed for reuse or
scientifically verified. Historical bytes can match under their own trusted
pins; this does not prevent rollback. No authority follows, no external
data is fetched, and no new license grant is implied.

## Optional two-locator coherence policy (0.1)

`check_two_locators(items, expected_pairs)` accepts exactly two ordered tuples
of independently selected contract/state SHA-256 pins and corresponding
closed dictionaries of raw reply, contract, locator state and source bytes.
Both pins are checked before either locator check executes. Existing
single-locator limits and semantics are unchanged. Both checks must match;
source URLs and source SHA-256 values must differ. Distinct URL/content
does not establish independent sourcing or authenticity.

The two exact typed reply projections must agree on every field other than
the separately bound locator context. List order remains significant. This
refuses cases where two independently pinned local contracts each match
their reply but disagree in polarity or routing. The ordered pair is a
caller-side policy, not a new grammar, receipt, source discovery mechanism
or semantic entailment check. There is no aggregate receipt. Historical
pairs may still match; no source/currentness/authorship, scientific truth,
authorization or publication is established. Tests use synthetic sources
and independently pinned synthetic contracts only.

### Opt-in query-reference policy (experimental)

`query_reference_policy.py` adds a **separate** contract, result and receipt profile for exact opaque HTTPS evidence references containing a bounded query. It does not change the existing generic checker, legacy audit, locator contracts or original receipts. A caller must explicitly select the new profile and independently pin the exact contract before requesting any response. `preflight` checks the trusted contract before dispatch, and `check` checks the request binding and exact projection. `make_receipt` and `verify_receipt` bind exact raw bytes under their own separate receipt profile.

`preflight` also checks that the compact exact bound reply (including its request binding) fits the shared byte, depth and token limits. If the trusted contract is valid but that compact reply cannot be parsed within the limits, it returns `EXPECTED_REPLY_LIMIT` before dispatch. A valid preflight does not promise that arbitrary formatting or a different reply will pass; `check` and receipt verification still inspect the actual bytes.

**License scope for this correction only:** the original new preflight feasibility code and boundary tests in `query_reference_policy.py` and `test_query_reference_policy.py` are licensed under [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0); the original new documentation paragraph is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This does not change the license of prior content, other files, third-party materials, or private experiments.

The narrow ASCII lexical grammar is a nonempty `key=value` list separated by `&`, with unreserved ASCII keys, values containing unreserved ASCII or well-formed percent escapes decoding to UTF-8, max 1024 query characters; case-folded duplicate keys, fragments, multiple literal `?`, raw `+`, credentials in authority, a conservative list of credential-like parameter names, and decoded control/format characters are rejected. Query spelling and order remain exact; no sorting, normalization, double-decode, network request, redirect, canonicalization, or semantic URL equivalence is inferred. Encoded delimiters remain opaque. **Lexical validation cannot determine if a URL is public, non-secret, safe to dereference, or authentic.** The caller must independently verify a reference is non-secret and appropriate to share; never put credential-bearing URLs in a contract or archive. Do not fetch a URL based on this check. A stricter per-application endpoint/key allowlist belongs in the caller's policy.

Example CLI: `python query_reference_policy.py preflight --contract contract.json --expected-contract-sha256 <independently retained digest>`; use `check` with the actual reply JSON on stdin. The original CLI remains unmodified. Result and receipts remain consistency checks with all authorization, producer authentication and truth flags false. This pragmatic query profile is not a general RFC URL parser or a native NOEMA grammar update.
