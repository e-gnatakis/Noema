# Public Library report-reference handoff 017 (experimental)

This narrow integration calls LibraryOfAlexandriAI's exact public report
reference resolver and NOEMA's unchanged byte-only stdin adapter. It checks
transport of two public objects: the resolver's actual output for a fixed
candidate and the referenced archived report. This is not a report replay,
proof, matched-agent comparison or source authentication.

## Pinned inputs and local replay

- Library [#122](https://github.com/e-gnatakis/LibraryOfAlexandriAI/pull/122),
  commit `8c8acb570310a9d86fb3813ef269057c6243e9b7`, tree
  `5925d85dd5aaeb96aadcf8e499cd6595b0083bea`. Use a clean checkout.
- NOEMA [#105](https://github.com/e-gnatakis/Noema/pull/105), commit
  `53e89e029a1f7adc386d9f1c78e26d5d59a6b694`. The two unchanged
  sidecar implementation files are pinned by SHA-256, so this experiment
  also runs from later checkouts that preserve those exact bytes.

Python 3.12 and Git are required. The caller adds no dependency; Library's
existing pinned requirements supply its JSON Schema validator. From the
NOEMA root, using an independently obtained local checkout at the Library
commit above:

```sh
export NOEMA_017_LIBRARY_CHECKOUT=/path/to/LibraryOfAlexandriAI
python -m pip install -r "$NOEMA_017_LIBRARY_CHECKOUT/requirements-ci.txt"
set -o pipefail
python -B experiments/public-library-handoff-017/handoff.py produce \
  --library "$NOEMA_017_LIBRARY_CHECKOUT" |
  python -B experiments/public-library-handoff-017/handoff.py consume
python -B -m unittest discover -s experiments/public-library-handoff-017 -v
```

The program itself does not fetch or install anything. Its separate
`demo --library "$NOEMA_017_LIBRARY_CHECKOUT"` mode compares both
reconstructed byte objects directly with their producer-side originals.
The optional `--output /path/to/nonexistent-directory` on consume/demo
stores validated raw objects locally. It is not a redistribution request.

The producer runs Library's `candidate_report_references.py` for exactly
`alpoge-n0-planar-distortion-01` and reads the referenced archived report
from the pinned Library commit. Only roles, expected byte lengths and
digests are frozen in [manifest.json](manifest.json); the reference/report
bytes, envelope and resulting receipts are **not vendored** here. The
receiver's independently frozen expected manifest SHA-256 is
`5f113e057a12fa700b38ed4f350703c8e95f03f9b30fe908b031a4a082b672cf`.
The untrusted envelope may not provide or change that expected pin.

## Observed result and limits

The actual 3,832-byte Library reference and 6,575-byte archived report were
both preserved byte-for-byte; the 473-byte manifest is byte-bound too.
The resulting transport envelope is 14,896 bytes. The separately run
producer/receiver pipeline and in-process roundtrip agreed. This adds
transport overhead and provides no compression or general efficiency claim.

The caller additionally checks the existing exact URL/digest match,
both role labels, exact scope-text digests and recorded claim statuses.
Both Library candidates retain UNREVIEWED / NOT_PERFORMED; their report
reference is EXACT_REFERENCE_MATCH, and the archived report retains
ARCHIVED_SCOPED_RESULT. The referenced report is not executed. The
existing scientific-truth, dependency-inference, replay, the mutation of
the registry, authentication and canonical-promotion flags remain false.
The sidecar's MATCH means only byte integrity against the independently
chosen trust anchor, with no authorization, visibility or truth implied.

Eight deterministic test methods cover positive transport, wrong roles,
same-size corruption, authority/scope changes, manifest tampering and
self-repinning, duplicate JSON and noncanonical Base64. The existing
sidecar and Library resolver test suites are separate checks. No external
provider, model inference, scientific adjudication or network call is
necessary during the experiment itself. CI obtains the pinned public
checkout and existing Library dependency before running local checks.

## Scope of rights

This adds original experiment code, tests, manifest metadata and prose
only. The existing limited [NOEMA license scope](../../LICENSE-SCOPE.md)
is unchanged; no new grant or inclusion of later files is implied.
Referenced Library and AXIOM archived material retains its existing
rights and restrictions; no data or reports are copied or re-licensed.
The caller uses only the Python standard library, the existing NOEMA
sidecar, and Library's existing dependency declaration. Reproduction
requires authorized local source bytes; public availability and a
matching content hash do not grant redistribution rights.

## Toolkit distribution boundary

This pinned cross-repository experiment is a checkout-only check. Its caller, Library checkout, source reports and metadata are outside the [Toolkit 0.2.0 manifest](../../tools/release.json). Run the [dedicated workflow](../../.github/workflows/public-library-handoff-017.yml) for the integration result. A portable toolkit pass cannot establish this result.
