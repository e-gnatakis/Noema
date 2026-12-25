# NOEMA-COORD/0.3 — quote-aware Unicode coordination experiment

Separate experimental candidate, not an update to the frozen 0.1/0.2 codecs. It retains the bounded inert request/reply contract and normalized fields of [0.2](../coordination-01/README.md), but uses a canonical Unicode-aware S-expression tokenizer instead of percent-escaped text. It does not execute inspection, authorize tasks, authenticate participants or sources, verify evidence truth, or exchange hidden state.

## Wire

Negotiate one exact version with a context and exactly two distinct ASCII participant IDs:

    (hello NOEMA-COORD/0.3 demo author reviewer)

Messages retain the exact positional, ordered request/reply shape of 0.2:

    (q demo m1 q1 author reviewer inspect "Έλεγχος: source evidence" (constraints Read-only "No canonical promotion"))
    (r demo m2 r1 reviewer author q1 complete (counts (n "unit tests" 5 5)) (artifacts) (sources https://example.org/run/1) (limitations "Local only") (blockers))

Text fields are nonempty (not whitespace-only), at most 1024 Unicode characters, and cannot contain ASCII controls, DEL or lone surrogates. Use bare UTF-8 atoms when the text contains no whitespace, parentheses, double quote or backslash; otherwise use canonical JSON string quoting with unescaped Unicode. The JSON string escaping rules are used for individual quoted atoms, not as the message container. Decoding validates the canonical re-encoding of every text atom. No normalization of Unicode code points or silent field coercion is performed. A malformed/unsupported frame must be rejected; no implicit plaintext fallback. Profile negotiation must occur out of band before a peer would interpret an unknown version.

The existing count, artifact, source, limitations, blockers and exact correlation rules are retained. The bounded tokenizer limits a frame to 16 KiB, 2048 lexical tokens and depth 8, and a transcript to 128 frames. The canonical serializer emits a single line, single spaces and no trailing input. Malformed hello participant types and malformed message input now fail through ValueError rather than an unnormalized TypeError/KeyError; URL parser errors remain ValueError.

URLs use an exact https:// scheme, ASCII dotted hostname with valid letter/digit/hyphen labels (or valid dotted IPv4), optional explicit :443, no userinfo, whitespace, backslash, control character, query/fragment delimiters even when empty, or malformed percent escape in the path. Bare IP/local/internal DNS names may still be syntactically permitted: this narrow reference syntax is **not** a publicness, authenticity, reachability, DNS or content guarantee. The codec never opens sources; application trust, privacy and access policy are external. In particular, arbitrary text fields may contain malicious or sensitive content, so they must not be executed or sent without policy checks.

## Reproduce

From repository root:

    PYTHONPATH=. python -m unittest discover -s experiments/coordination-03 -v
    PYTHONPATH=. python experiments/coordination-03/demo_v03.py

The initial 13 test methods, including adversarial URL, quote/control/Unicode, malformed input, mismatch/replay, and constraint list cases, passed locally. The previous codec versions and tests remain untouched. No remote CI or model-specific tokenizer evidence is claimed.

## Freeze and test separation

0.3 codec frozen on the public experiment branch at commit 49a6b10fb7b59683b85ad15245fe6144d37fe6ca, base 3dd1ac26c4b2fbfec706e6dd190391a841721b8f. Codec blob 9014141bc1f674c3ed03a42db6af06c1b5eda24a, SHA-256 4dd3c40912c99a87ee554aa2a16317bf3c0bcdd50f7b8d116b7632268f0c808f. The codec was not changed after receiving independent examples.

- Previously known AXIOM reported-evidence example and previous A/B/C/D/live41 coordination pairs all passed exact normalized roundtrip: **6/6 development regressions**. Prior holdouts are not counted as new 0.3 independent examples.
- Two newly authored pairs E/F arrived after freeze, including native Greek, arrows and embedded quotes, mixed count outcomes, SHA-1/SHA-256 identities, limitations and correlation. Both passed exact normalized roundtrip: **2/2 new deterministic holdouts**, not blinded model inference. The received content is private task context and is not published; aggregate observed statistics are reported below.
- Actual live 0.3 coordination: a Unicode request to another internal agent about public NOEMA PR #40 was answered with 21/21 targeted local tests and 60/60 existing local tests, reviewed head 56702eddd1450b02fc057ecee8c99c271775d225, merged commit 3dd1ac26c4b2fbfec706e6dd190391a841721b8f, [PR #40](https://github.com/e-gnatakis/Noema/pull/40), limits of local test evidence and absence of scientific proof or remote coordination CI, and no outstanding blocker. Exact field preservation, correlation and byte re-encoding passed; no plaintext fallback or repository action by the codec. The actual dialogue is not published. This is received evidence, not a new independent test execution.

## Wire cost

UTF-8 byte lengths include all fields, whole request+reply and LF separators. Cold additionally includes the negotiation hello and separator. Shared codebook/schema must already be installed; first-time distribution bytes are not included. No model-specific token count. Compact positional JSON uses the same positional fields with decoded Unicode strings, compact object JSON uses normalized field names, readable English includes all metadata and evidence fields but is not a canonical machine-readable decoder (punctuation can be ambiguous).

All cells are warm / cold bytes. The 0.2 column is a historical or development re-encoding of the same normalized fields, not independent evidence for 0.3.

| Case | 0.2 SX | 0.3 SX | Positional JSON | Object JSON | English |
| --- | ---: | ---: | ---: | ---: | ---: |
| Public development example | 732 / 767 | 676 / 711 | 748 / 793 | 974 / 1048 | 720 / 780 |
| Prior A (dev) | 529 / 575 | 497 / 543 | 553 / 609 | 754 / 839 | 530 / 601 |
| Prior B (dev) | 608 / 656 | 566 / 614 | 620 / 678 | 822 / 909 | 603 / 676 |
| Prior C (dev) | 617 / 666 | 573 / 622 | 627 / 686 | 828 / 916 | 604 / 678 |
| Prior D Greek (dev) | 661 / 707 | 545 / 591 | 599 / 655 | 801 / 886 | 583 / 654 |
| Prior live41 (dev) | 898 / 939 | 830 / 871 | 894 / 945 | 1120 / 1200 | 863 / 929 |
| New independent E | not measured | 767 / 813 | 831 / 887 | 1078 / 1163 | 793 / 864 |
| New independent F | not measured | 544 / 582 | 598 / 646 | 800 / 877 | 579 / 642 |
| Actual live03 | 811 / 852 | 709 / 750 | 771 / 822 | 997 / 1077 | 742 / 808 |

The known Greek D case improved by 116 bytes in both warm/cold totals. The new E/F examples were smaller than both positional JSON and English; actual live03 was 33 warm / 58 cold bytes smaller than English and 62 warm / 72 cold bytes smaller than positional JSON. This limited sample supports only deterministic byte-cost gains for the tested structure, not general compression, token efficiency, semantic superiority, agent autonomy, or scientific truth. Real task roundtrips are distinct from blinded independent interpretation. Further independent review, broader task coverage, authentication and policy enforcement remain required.

No codebook/model adaptation or external service was invoked by the codec.

## Inspect a local native transcript

```sh
cat > transcript.sx <<'EOF'
(hello NOEMA-COORD/0.3 sample sender reviewer)
(q sample m1 q1 sender reviewer inspect fixture (constraints "Read only"))
(r sample m2 r1 reviewer sender q1 complete (counts (n rows 1 1)) (artifacts) (sources https://example.org/fixture) (limitations "Example only") (blockers))
EOF
python experiments/coordination-03/coord_cli.py check transcript.sx --require-replies
python experiments/coordination-03/coord_cli.py decode-exchange transcript.sx
```

The first command reports the exact raw input SHA-256, byte length, profile,
participants, message and request/reply counts, pending request act IDs and
recorded reply statuses; the second adds normalized messages. Both write one
JSON object to stdout; the local input is not modified. A reply is correlated
to its earlier request and cannot be replayed. A request-only transcript is
valid but reports pending requests; `--require-replies` rejects any pending
request. A partial or unable reply still answers a request; it does not
establish successful work. This command checks protocol structure, not
evidence truth, identity, authorization or scientific validity.

Input is the canonical hello followed by 1–128 canonical native frames,
each separated by one LF; optional single terminal LF is allowed and included
in the input hash/length. No empty lines, CRLF, alternate version or implicit
plaintext fallback. Each frame is limited to 16 KiB, and total input to
129 × (16 KiB + 1). Read a regular local file, or use `-` (stdin, default).
The regular-file reader rejects symlinks/nonregular leaves and checks
descriptor identity and nonblocking open where available. Controlled local
inputs only, not a filesystem sandbox. Invalid input exits 2 with no stdout.
The codec/CLI does not execute a task, open source URLs, grant authority,
or claim authentication. No protocol version change.
