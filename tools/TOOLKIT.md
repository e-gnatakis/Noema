# NOEMA Discourse Toolkit 0.1.0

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

## Reproduce the checks

```sh
python tools/test_toolkit.py
python tools/local_acceptance.py --json
python tools/build_toolkit.py
```

The suite compares both runtimes on 251 frozen profile-specific cases (73 accepted with exact normalized data and state, 178 rejected). It also checks Python re-encoding and CLI failures. The separate six-stage integration gate covers selected cases including branch merge, report comparison and conflict handling. The builder writes a new ZIP in the working directory and refuses to replace an existing one.

These are software conformance checks. Natural-language translation, independent provider trials, scientific truth, production security and general advantages over JSON remain outside this release. Use local non-sensitive test data. No new license or redistribution rights are granted by packaging.
