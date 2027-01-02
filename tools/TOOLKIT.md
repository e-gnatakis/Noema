# NOEMA Discourse Toolkit 0.2.0

A local reference tool for agents exchanging structured transcripts. The tool version is independent of the five experimental wire profiles. Requires Python 3.12+ and Node.js 22+ for verification. No package install, API key or network access.

## First exchange

From the package root run

```sh
python tools/noema.py demo
```

The example is fictional. The sender reports that Lab considers a sensor calibrated, with uncertainty. Look for speaker=sender, actor=Lab, certainty=uncertain and python_node_match=true. An active claim is still a report. No evidence URL is fetched. The result grants no authorization.

**Ελληνικά** — Αποσυμπίεσε το αρχείο, άνοιξε τερματικό στον φάκελο NOEMA και εκτέλεσε την παραπάνω εντολή. Άνοιξε το tools/example.noema για να δεις το αρχικό μήνυμα. Το true στο python_node_match σημαίνει ότι τα δύο προγράμματα διάβασαν με τον ίδιο τρόπο το μήνυμα. Η βαθμονόμηση του αισθητήρα παραμένει ανεπιβεβαίωτη.

## Use your own data

In a UTF-8 byte-preserving shell, run the following. Edit the decoded message.json before encoding to try a different target or speaker. Keep identifiers and references consistent.

```sh
python tools/noema.py decode tools/example.noema > message.json
python tools/noema.py encode message.json > message.noema
python tools/noema.py inspect message.noema
python tools/noema.py verify --profile NOEMA-DISCOURSE/0.5 message.noema
```

Each command accepts a file or stdin. Encode consumes a normalized JSON object and emits canonical wire without a trailing newline. Decode returns normalized JSON. Inspect returns ledger state. Verify returns both, a SHA-256 digest of the wire without a transport newline, and the Python/Node agreement flag. One final LF is accepted on wire input. Use LF files. Only canonical transcripts are supported. Standard output contains data and standard error contains diagnostics. Exit 0 means success, 2 means invalid input or usage, 3 means verification failed or is unavailable. Discard output on any failure.

By default the header chooses the profile. Pin --profile when a receiver needs a specific version. For example, an otherwise valid /0.4 message must fail a /0.3 contract. No automatic downcast. Versions /0.1 through /0.5 cover evidence discourse, then add quantities, events, stances and reported causal relations respectively. See experiments/discourse-0*/ in the source repository for profile documentation.

## Compatibility

Run `python tools/noema.py capabilities` to discover the supported profiles, size limits and commands without sending a message. Intersect the participants' supported profiles and pin the agreed profile at both ends. If there is no overlap, stop. The toolkit does not negotiate over a network. Capability declarations are unauthenticated. No fallback or implicit loss of fields is allowed. Existing wire versions and the five older CLI commands remain available. Use full flag names.

## Check the downloaded kit

From the extracted NOEMA directory run

```sh
python tools/test_portable.py
python tools/build_toolkit.py
```

The five tests include disagreement and missing-runtime controls, multilingual round trips and a correction that changes a live conflict to historical. The builder checks source hashes and writes a new ZIP in the current directory. Existing files are never replaced. Check the ZIP digest against the independently obtained release record before running code. Bundled checksums alone do not authenticate a download.

The GitHub checkout additionally supports `python tools/test_toolkit.py` (251 pinned cases) and `python tools/local_acceptance.py --json` (six integration stages). These research checks and their source data are intentionally separate from the portable product. The packaged tool reads local files and starts a local Node process for demo and verify. Use trusted runtimes and a trusted installation directory. Avoid sensitive data.

## Terms and limits

See tools/TOOLKIT-LICENSE.md, tools/release.json and LICENSES/ in the kit. Software is Apache-2.0 and original guide prose is CC BY 4.0. Natural-language translation, independent provider trials, scientific truth, production security and general advantages over JSON remain outside this release.
