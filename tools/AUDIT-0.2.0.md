# Discourse Toolkit 0.2.0 release audit

2 January 2027 · Baseline a1261a7a149881fe99e105e1b6a7631d69328c0e · Python 3.12.16 · Node.js 24.24.0 · Linux

## Decision

Release the offline structured-message CLI. Replace the 0.1.0 ZIP for distribution. Keep all five wire profiles experimental. Neither a production network service nor a ratified general language was evaluated. This maintainer-side review is not an independent security certification or legal opinion.

Expected ZIP SHA-256 from the LF checkout

```
33662126fffa13f120a81829de822ad2dadaee5b2bfad58831769da6b6b2494e
```

## Findings and disposition

| Priority | Observed gap | Resolution and check |
|---|---|---|
| High | Phase one covered only 14 exact revisions. The old ZIP mixed research fixtures, archived reports and runtime code without complete package terms. | Removed all research fixtures and report flows from the ZIP. A release manifest covers 20 inputs including both publisher texts, verified against the source blobs in LICENSE-SCOPE.md. The grant limits rights to the licensor's own original work. No outside code was imported. |
| High | The previous builder regenerated checksums even if a runtime file changed. | Reject drift before writing. A clean extraction rebuilt byte-identically. The negative control modifies the example and requires refusal. A manifest and hashes alone cannot authenticate a maliciously replaced distribution. |
| Medium | Previously the CLI accepted shortened profile flags and a peer output error could be classified as bad user input. | Require full flags and classify malformed, missing, timed-out, old or disagreeing Node peers as failed verification. Test wrong profiles and duplicate keys. |
| Medium | The CLI imported the research acceptance harness. Earlier workflow paths missed the CLI release. | Isolated the runtime, retained the full research tests in Git and added portable tests. |
| Medium | A historical /0.3 refusal uses a valid /0.4 header. Auto-detection alone cannot enforce the receiver's contract. | Test pinned profiles and expose capabilities for discovery. The application must select the agreed profile. |

## Evidence

Local execution covered 575 successful Python unittest cases including two release checks, and 58 successful Node tests. Repeated portable runs are counted once. The 251 vector comparisons are subcases, not additional tests in that sum. The frozen six-stage local integration passed, including three public report comparisons and 51 appended claims. 73 accepted and 178 refused transcripts matched profile-specific expectations. Reproduce the release checks from the repository with

```sh
python tools/test_toolkit.py
python tools/test_portable.py
python tools/test_release.py
python tools/test_local_acceptance.py
python tools/local_acceptance.py --json
python tools/build_toolkit.py
```

The wider review covered tests under tests/validation and 33 experiment directories that ran locally, including B11, compact wire, coordination, native discourse, guard, task roles, and pinned AXIOM inputs. Local setup failures for missing specifications and pinned source bytes were resolved using their recorded versions. [Library handoff 017](../experiments/public-library-handoff-017/README.md) separately requires a clean external Git checkout. Its setup failed locally and contributes zero tests to the total. Check the dedicated GitHub Actions run on the release PR. Inspected 29 indexed workflow definitions for permissions and coverage. Older jobs still include mutable action tags. This was not a replay of every historical CI job, a review of every research note or a review of private participant data.

## Related designs

* [A2A](https://a2a-protocol.org/v1.0.0/specification/) separates capability discovery and version agreement. The CLI exposes a local JSON capability report. No A2A transport or compatibility is claimed.
* [ANP](https://github.com/agent-network-protocol/AgentNetworkProtocol) treats discovery and identity as distinct concerns. The local report provides no identity proof or action authority.
* [TOON](https://github.com/toon-format/spec) publishes reference fixtures. NOEMA retains its own frozen cross-runtime cases separately from portable synthetic examples. Wire size and model utility require separate controlled comparisons.
* [SPADE](https://github.com/javipalanca/spade) provides an agent runtime. NOEMA leaves scheduling, delivery and network trust to the host application.

No code, models, corpora or dependencies from these projects are bundled. These are design comparisons only.

## Residual limitations

Use trusted local runtimes and paths. No authentication, sandboxing, general natural-language parser, cross-provider blind replication or token-saving guarantee. Third-party rights and provenance outside the [exact release scope](TOOLKIT-LICENSE.md) remain unreviewed. License checks verify scope and content hashes, not the chain of title of every historical contribution.
