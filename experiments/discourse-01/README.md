# NOEMA-DISCOURSE/0.1 (experimental typed evidence ledger)

This separate version is not a change to COORD/0.3 or Run 002. It preserves attributed actor separately from transmitting speaker, scoped count or fact, explicit polarity and qualified/unqualified reported stance, source references, reported conflict without fabricated dispute, correction/withdrawal history, unknown/open questions, matching answers and reported dependencies.

## Grammar and semantics

Canonical one-line S-expression frames separated by LF, strictly no empty frame or trailing LF in the library. IDs are ASCII letters followed by 0–63 ASCII letters/digits/underscore/hyphen. Text is a nonempty bounded Unicode atom or canonical JSON-quoted string (COORD/0.3 lexical contract). Max 128 records, 16 KiB per frame. A session is headed by `(hello NOEMA-DISCOURSE/0.1 CONTEXT PARTICIPANT PARTICIPANT...)` (2–16 distinct participants). Every record has unique ID and declared speaker. Every reference points backward.

```
(scope ID SPEAKER DIMENSION TARGET)
(source ID SPEAKER HTTPS-URL)
(claim ID SPEAKER ACTOR MODE SCOPE CERTAINTY STATEMENT (evidence SOURCE-ID...))
(conflict ID SPEAKER LEFT RIGHT)
(correct ID SPEAKER ACTOR OLD NEW (evidence SOURCE-ID...))
(withdraw ID SPEAKER ACTOR OLD (evidence SOURCE-ID...))
(open ID SPEAKER SCOPE QUERY REASON)
(answer ID SPEAKER QUESTION CLAIM)
(depend ID SPEAKER SCOPE TARGET CONDITION PREREQUISITE)
STATEMENT = (count METRIC PASSED TOTAL UNIT) | (fact PREDICATE SUBJECT affirm|deny)
QUERY = (count METRIC UNIT) | (fact PREDICATE SUBJECT)
MODE = alleged | observed | reported
CERTAINTY = certain | uncertain
REASON = clarify_scope | unknown_evidence
CONDITION = all-pass | affirm | resolved
```

Source references are syntactic, not opened or authenticated. Certainty is reported stance, not truth. Claims must cite at least one source; scoped facts and counts preserve explicit polarity or exact bounded integer values. Conflict records require active claims with matching scope and statement signature but differing values; they never assert dispute intent. Correction requires same attributed actor, scope and signature, later active replacement with changed value/mode/stance. Withdrawal requires matching attributed actor. Both preserve history. The sender is not assumed to be the external actor or authorized agent. A question may receive a reported answer linked to an active certain matching claim; its answer becomes stale if that claim becomes inactive. A reported resolution does not adjudicate competing active claims, including an explicit live conflict. A resolved dependency reflects this exact recorded answer only. Dependencies reference exact claims/questions, not automatic substitutions; inactive/uncertain/zero-denominator prerequisites are unknown. Met means only a specific recorded prerequisite, not overall consistency, proof, release approval or authority.

## Try it

```sh
python experiments/discourse-01/discourse_cli.py check <<'EOF'
(hello NOEMA-DISCOURSE/0.1 demo a b)
(scope s1 b group G)
(source e1 b https://example.org/study/one)
(claim c1 b A alleged s1 certain (count matches 5 5 observations) (evidence e1))
(claim c2 b B observed s1 certain (count matches 4 5 observations) (evidence e1))
(conflict f1 b c1 c2)
EOF
python -m unittest discover -s experiments/discourse-01 -v
```

`decode` produces normalized JSON; `render` provides human-readable output. No execution, authentication or scientific verification.

## Recovery boundary

An earlier local implementation and frozen synthetic two-case internal-agent diagnostic ran before the cloud computer restarted. The recorded actual trial produced 12/12 exact native normalized replies, 6/6 complete pairs, application bytes 8202 SX / 8706 positional JSON / 8803 controlled English. Original manifest SHA-256 79f5406ec9c86be6d619e53bbbdcf81a68696dc8b8117a8d787fb325ea23d077; exact raw relays were recovered privately. Uncommitted original code/scorer/manifest files disappeared in the restart. This is a reconstructed implementation, not a byte-identical recovery or renewed benchmark claim. New independent review and fresh verification are required; do not infer general superiority.

A separate retrospective comparison tool, `python experiments/discourse-01/recovery_compare.py < recovered-actual.json`, decodes the captured JSON and controlled-English record forms and compares each normalized first-turn and cumulative transcript to the recovered native SX transcript. Actual post-recovery execution: all six case×format chains matched across both turns. Captured reply bytes (without prompt setup) are SX 1,282 / JSON 1,668 / English 1,519. This is cross-format equivalence against recovered SX, not the lost original frozen scorer, independent gold, or reproducible full prompt-cost comparison. The raw archive remains private.

## Fresh post-recovery diagnostic

See [Diagnostic 001](fresh-diagnostic-001.md), a new independently authored and durably preregistered actual internal-agent screen. It is separate from the reconstructed historical run above.

See also [Multiparty grammar reuse A/B](multiparty-reuse-001.md), measuring actual pinned public-artifact inspections and complete grammar distribution overhead across all three forms.

See [Actual-artifact quality diagnostic](quality-actual-001.md) for a held-out conditional evidence task with free new IDs and a preserved semantic failure despite structural validity.

See [Explicit task-contract checking and repair](task-contract.md) for a separate validator that catches valid-but-wrong task-specific terms without claiming truth or authority.

For bounded independently computed metadata counts against caller-pinned local JSON bytes, see [offline pinned count comparison](evidence-count.md). This is separate from task contracts, scientific proof validation and authorization.

For a reusable handoff combining independent task and evidence verdicts, see the [replayable bound task receipt](task-receipt.md). It binds the unique new claim rather than a prior accepted claim and never grants authority.

The [independent JavaScript receipt consumer](receipt-interop.md) checks cross-runtime canonical hashes and recorded-state consistency, not SX/count replay or authenticity.

The [independent JavaScript discourse decoder](discourse-interop.md) implements exact canonical SX and typed ledger state, with frozen valid/invalid conformance and an explicit interoperability boundary. Neither reference proves truth or authorizes execution.

An [actual Palmer cross-project handoff](palmer-handoff.md) uses the merged LibraryOfAlexandriAI public research packet, native SX, exact local evidence comparison, Python replay and independent JS decoding/integrity. It counts artifact path membership only, not scientific truth.

For exact rational quantities with explicit uncertainty and reported provenance, see the separate experimental [NOEMA-DISCOURSE/0.2 profile](../discourse-02/README.md). /0.1 intentionally rejects its new statement/query form; legacy-only projection is explicit and exact.
