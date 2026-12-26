# Fresh typed discourse diagnostic 001

**Status: completed exploratory internal-agent comparison; not a language ratification.** The previous workspace-loss incident made the earlier benchmark only retrospectively recoverable. This run instead committed the independent case author's gold, full exact request packets and scorer/dependencies to a private, versioned evidence archive before dispatch, and each actual application reply was committed before scoring. The preregistered archive SHA-256 is `3e90083ce071d4f9859bed11bfb08420ae8ee7fbe51a461bc3f1daadecc56d59`. Public codec revision: `d5ab334773d82fa9c6deda70837b974d861be313`.

## What we tested

An independent internal case author supplied two new fictional two-turn cases. Before freeze, vocabulary and certainty enum were aligned to the public grammar; no receiver responses had been obtained. Each case was presented in three forms with the **same normalized semantics**, prescribed identifiers/order and source narrative:

- A report uses counts measured in two distinct units, one qualified and one unqualified. A later correction supersedes the particular observation on which the earlier answer and prerequisite depended. The answer must become stale and the specific old prerequisite unknown, not silently redirected.
- Two attributed reports differ in polarity. An explicit conflict is recorded only when the source reports it; one claim is subsequently withdrawn. The conflict becomes historical, the answer stale and the prerequisite unknown. The remaining observation is not retracted. No authority is established.

There were six fresh context-isolated internal receiver sessions (one per case/format), each instructed not to consult tools or files, and one follow-up to the **same receiver context** with the new record, without resending the format legend. No gold or semantic feedback was sent to receivers, and no retry was made. This is a fresh application-level setup and warm application-level follow-up, not a measured model-cache or token-context effect. The persisted archive does not authenticate receiver identity, model/provider identity or actual absence of retries; these are recorded operational conditions of the dispatch. The format-specific legends and controlled output forms are part of the treatment, so this is not comparison against unrestricted natural English.

## Actual results

| Representation | Exact normalized turns | Exact complete two-turn chains | Prompt UTF-8 bytes | Reply UTF-8 bytes | Total application bytes |
|---|---:|---:|---:|---:|---:|
| SX | 4/4 | 2/2 | 7,853 | 1,109 | 8,962 |
| Compact positional JSON | 4/4 | 2/2 | 7,947 | 1,421 | 9,368 |
| Controlled English | 4/4 | 2/2 | 8,149 | 1,282 | 9,431 |

All twelve normalized turns were structurally valid and exactly matched independent gold. In both cases the derived ledger states matched: stale answer and unknown referenced prerequisite, with no established authority. The conflict/withdrawal case retained the remaining active claim and marked the explicit conflict as historical.

In this limited observed sample SX used **406 fewer application bytes (4.33%) than positional JSON** and **469 fewer (4.97%) than controlled English**, at equal exactness. Replies alone were 312 and 173 bytes smaller respectively. The application totals include the complete recorded first prompt (shared instructions, representation legend, data, request) and follow-up prompt, and actual captured replies. They exclude provider wrappers, internal context, transport framing, tokens and latency. They do not establish general model efficiency or superiority.

## Independent verification and controls

A separate internal verifier checked the exact frozen archive checksum, all five source-file hashes, all twelve prompt hashes and byte counts, regenerated the freeze byte-for-byte, and reproduced the stored scorer output byte-for-byte from the committed raw replies. It independently confirmed the actual byte totals and derived stale/unknown states.

Controlled mutations **not counted as actual model trials** demonstrated the distinction between syntactic and semantic failure: changing the corrected count preserved syntax but failed exact reconstruction; changing the correction actor or using an undefined evidence ID was rejected. The original freeze and actual attempts remain unchanged. The public report contains only anonymized synthetic task descriptions and aggregate results; the complete raw evidence is retained privately.

## What we learned and what to test next

Moving the previous free-text attribution, uncertainty and history fields into typed records eliminates the earlier alias-scoring ambiguity for these bounded cases. However the two cases still have a ceiling (all formats exact); the schema and IDs constrain the output, and this result does not show that SX causes better semantic reasoning. Cold setup is most of the application cost. The next design hypothesis is that a **version-pinned reusable profile with an explicitly negotiated shared grammar** can reduce first-contact overhead without hiding schema distribution cost or changing fidelity. Compare all three formats fairly under both cold distribution and already-shared grammar, include longer multi-party tasks, ambiguous scopes and actual public-artifact inspection, and retain failures. This experiment supplies evidence for the expressive contract, not independent scientific truth or production-ready agent authorization.
