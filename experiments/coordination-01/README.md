# NOEMA-COORD coordination candidate

Experimental, inert S-expression profile, not a normative NOEMA language or NOEMA-SX/0.2 lexicon extension. It reuses the bounded SX parser, not its semantics. The profile handles non-sensitive public task inspection evidence. No execution, authentication, permission grant, delegation, hidden state exchange, or network access is implemented. A report of test results does not certify scientific truth or release readiness.

## Wire contract (0.2)

One canonical UTF-8 frame per line. Exactly two participant IDs. Negotiation:

    (hello NOEMA-COORD/0.2 context participant-a participant-b)

After negotiation, a request asks for a read-only inspection of public evidence, returning counts, artifact identities, source URLs, limitations and blockers where applicable:

    (q context message act speaker recipient inspect TARGET (constraints TEXT TEXT))

A reply reverses parties and references an earlier request act:

    (r context message act speaker recipient request-act complete (counts (n unit 5 5)) (artifacts (a tested git-sha1 DIGEST)) (sources URL) (limitations TEXT) (blockers))

Context, message, act, participant and reply-reference IDs are ASCII letters followed by up to 63 ASCII letters, digits, underscores or hyphens. Sections must occur in that order. Repeated entries are bounded to 16 per section. The counts section contains ordered (n LABEL PASSED TOTAL) records: unique text labels, nonnegative canonical decimal integers <=999999999, passed <= total. The artifacts section contains ordered (a ROLE ALGORITHM DIGEST) records: unique text roles; lowercase git-sha1 (40 hexadecimal digits) or sha256 (64 hexadecimal digits). Sources are distinct reported reference strings parsed as HTTPS URLs, with a nonempty hostname, no parsed userinfo, no nonempty parsed query/fragment, and parsed port absent or 443. This is a limited syntactic check, not a DNS/publicness guarantee, and accepts empty query/fragment markers and some questionable authorities (see independent review below). Sources are never fetched by the parser. Limitations and blockers are ordered text atoms. Status is complete (requires at least one count and source, no blocker), partial, or unable (requires >=1 blocker).

TARGET, TEXT, LABEL, ROLE and URL use canonical UTF-8 percent encoding, unescaped only for RFC 3986 unreserved ASCII and : / @; a nonempty scalar text of at most 1024 characters, no ASCII controls. Constraints are an ordered list of 1–16 nonempty text atoms. 0.1 instead uses a single scalar constraint and restricts count labels and artifact roles to identifier syntax. Both versions reject incompatible negotiation; neither silently coerces the other.

The parser rejects trailing input, noncanonical spaces/escapes, many malformed nested fields, unknown status, wrong session/parties, duplicate act/message IDs, unmatched and repeated replies. Some malformed structures fail via unnormalized exceptions (see independent review below). Transcript bound 128 frames; individual frame bound 16 KiB, parser bound 2048 tokens/depth 8. This is not a signed/authenticated transport and cannot prove that a digest or a URL is genuine. Do not send sensitive material in any text field. Unknown profiles must be rejected, and an unsupported task must use explicitly labeled plaintext fallback (charged in full to wire size) or be rejected. Never silently discard unsupported fields.

## Reproduce

From repository root:

    PYTHONPATH=. python -m unittest discover -s experiments/coordination-01 -v
    PYTHONPATH=. python experiments/coordination-01/demo.py
    PYTHONPATH=. python experiments/coordination-01/demo_v02.py

The initial tests and structural regression tests contain adversarial subcases. The known public AXIOM example uses reported PR test evidence, not newly executed AXIOM tests. The normalized request and response roundtrip losslessly using both contracts. Sources are not opened by these tests.

## Frozen development and independent probes

- 0.1 freeze: local commit 413ba8183696a02eefaf7c3d6be93fc4e898d9ec; codec SHA-256 2b5bf71f73df97ade0323d55b9a7a7dff7ffff7b3cda5d72428a8c06b32e2a6c.
- Two independently authored review-task pairs were supplied **after** freeze. Both requests failed on constraint lists rather than scalar; both replies failed on count labels containing spaces, and after isolating labels, artifact role names containing spaces also failed. Exact whole-pair roundtrip: **0/2**. Neither message was rewritten to manufacture success.
- 0.2 freeze: local commit 38b4ddd3a184d97298643c99481c1c53515f2718; codec SHA-256 d7d205182c94205e29f805fc518c7be31dde81372614855536c61a15aef37795.
- Both earlier failures passed exact roundtrip on 0.2, **2/2 known development regressions**. Two new independently authored pairs arrived after the 0.2 freeze, including a Greek target. Exact reconstruction passed **2/2 new pairs**. Codec compared byte-for-byte unchanged from freeze.
- Private task transcripts are not published; sanitized structural regression tests demonstrate the failure shapes and the 0.2 repair. Independent probe aggregate statistics are observed local results, not independently reproducible from the public corpus. These are deterministic parser roundtrips, not model-to-model semantic reconstruction, so no interoperability or semantic superiority inference follows.

## Wire measurement

All rendered UTF-8 bytes counted including LF separators, request/reply metadata and, for cold measurement, the negotiation frame plus LF. The peers must already possess the codebook/schema; distributing the initial profile document and implementation to a new peer is **not included**. Unknown profiles are rejected. No model-specific tokenizer was available. Positional JSON uses identical positional fields with native decoded values; object JSON uses normalized keys; English expresses transport metadata, evidence fields, status and empty blockers. The English comparator is a readable rendering, not a canonical machine-readable decoder; punctuation may be ambiguous. No actual model token count or semantic fidelity experiment is implied.

Values below are warm / cold total bytes.

| Case | COORD SX | Compact positional JSON | Compact object JSON | English |
| --- | ---: | ---: | ---: | ---: |
| 0.1 known dev example | 724 / 759 | 732 / 777 | 972 / 1046 | 721 / 781 |
| 0.2 known dev example | 732 / 767 | 748 / 793 | 974 / 1048 | 720 / 780 |
| 0.2 former failure A (regression) | 529 / 575 | 553 / 609 | 754 / 839 | 530 / 601 |
| 0.2 former failure B (regression) | 608 / 656 | 620 / 678 | 822 / 909 | 603 / 676 |
| 0.2 fresh holdout C | 617 / 666 | 627 / 686 | 828 / 916 | 604 / 678 |
| 0.2 fresh holdout D (Greek target) | 661 / 707 | 599 / 655 | 801 / 886 | 583 / 654 |

This candidate does not systematically beat positional JSON or English. In C warm SX is 13 bytes larger than English; in D percent-encoding of non-ASCII text materially increases wire size (SX +78 warm, +53 cold versus English). Profile/codebook transport, authentication, model tokenization, blinded independent semantic reconstruction, and actual task coordination utility remain untested. Future work should test a quote-aware Unicode representation against the same baselines with a separate frozen version rather than revise this candidate after seeing holdouts.

## Security and practical use

This is a read-only experimental codec. A decoded request is not an executable instruction or grant. Authentication, authorization, privacy, and consent remain application responsibilities. Arbitrary content may contain malicious or sensitive text; do not treat it as trusted or execute it. No network, external tools or models are invoked. The parser is not an evidence verifier and accepts reports without checking their truth.

## Actual live 0.2 coordination (post-freeze, no codec change)

A live read-only request to another internal agent asked for the current review status of public LibraryOfAlexandriAI PR #41. The reply reported 11/11 focused inspector tests, 1/1 PR CI workflows, reviewed head `bf0cfe2bbb18e5ed35d7a9eb1e6aa6dc8fac2d67`, merged commit `47577a9a95561b5959aaff1244882bcf81e252d3`, [PR #41](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/41) and [Actions run](https://github.com/e-gnatakis/LibraryOfAlexandriAI/actions/runs/51789800670) as reported sources. The reply distinguished its limited read-only scope, empty unchanged canonical registry, and lack of scientific proof from an empty blocker list. Exact frame/correlation validation and byte-for-byte re-encoding passed; the four ordered request constraints and all reply fields remained intact. No plaintext fallback, no execution by the codec, no scientific tests rerun. Raw internal dialogue is not published.

| Live pair encoding | Negotiation bytes | Warm bytes | Cold bytes |
| --- | ---: | ---: | ---: |
| COORD SX | 40 | 898 | 939 |
| Compact positional JSON | 50 | 894 | 945 |
| Compact object JSON | 79 | 1120 | 1200 |
| Readable English | 65 | 863 | 929 |

Actual wire comprised 310-byte request and 587-byte reply plus LF delimiters; cold includes the 40-byte hello. As above, shared schema distribution is excluded. SX was larger than English by 35 warm / 10 cold bytes, and larger than positional JSON by 4 warm bytes but smaller by 6 cold bytes. This is one actual successful coordination exchange with exact field preservation, not a blinded semantic study, independent scientific verification, or model-token comparison.

## Independent review limitations (frozen codec unchanged)

The review confirmed experimental scope but identified reproducible contract gaps: `https://example.org?`, `https://example.org#`, `https://example.org:`, and `https://-bad.com` are accepted by the limited URL check. URLs cannot be assumed genuine or public. A malformed hello with nested participant list, e.g. `(hello NOEMA-COORD/0.2 c (a b) c)`, raises `TypeError` rather than a normalized `ValueError`. These are confirmed implementation shortcomings, not claimed accepted wire grammar or production safety. Arbitrary text privacy and trust policy remains the caller's responsibility. The two frozen codec blobs are unchanged; stricter URL/identifier validation, normalized error handling and efficient Unicode length-prefixed or quoted text atoms are prospective work for a separately frozen v0.3 candidate, not present functionality.
