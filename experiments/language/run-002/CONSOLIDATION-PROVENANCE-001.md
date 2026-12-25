# Run 002 clean research consolidation 001

Status: **draft research milestone, independent scope review pending**. No language ratification, security certification, leaderboard, completed external decoder execution, or scientific superiority claim.

## Exact provenance

Base: current main at `04009a392d353a43d33bd02aedf9e1ce94c1e1cc`. Source stack at extraction:

| PR | Head | Parent |
|---|---|---|
| [#28](https://github.com/e-gnatakis/Noema/pull/28) | `14f49e6c42d3feeb800bd21f1ea394b207fa6b7d` | main prior base |
| [#30](https://github.com/e-gnatakis/Noema/pull/30) | `dea66b52e0a20c27fbf567f3be7526c0e36de089` | #28 |
| [#33](https://github.com/e-gnatakis/Noema/pull/33) | `be1065f7d1212cb1aa76f6e55677595129b8c339` | #30 |
| [#34](https://github.com/e-gnatakis/Noema/pull/34) | `59a638e443364d1a5184c7ad5f1a913c397bf602` | #33 |
| [#35](https://github.com/e-gnatakis/Noema/pull/35) | `d7fe2626b7c70ab67214e065474cb01de5f7877f` | #34 |

The extracted source tree is `bdb0906b9b72ef9fe7a1c63a0ff0284b5e764ea1`.
All 46 original Run 002 files, three imported SX parser/lexicon/context modules, one baseline lexical registry, and their three direct test suites are copied byte-for-byte. The [source manifest](CONSOLIDATION-SOURCE-001.json) records the SHA-256 of all 53 copied files. Two new provenance files and one adapted workflow are additional to those copies. No original stack branch or PR is changed.

Dependency chain: the Run 002 tests import the SX parser and lexical validator; the parser imports the isolated lexical validator and context-registry validator. These modules use the Python standard library. The lexical tests and Run 002 tests load the baseline `net_ops_02.json` registry, and Run 002 additionally uses its separate experimental registry and fixtures. The 60 direct-module tests exercise all three included dependencies, without modifying their behaviors.

Excluded: wider authentication, cryptographic interoperability, governance/checkpoint/policy, concurrent histories, B11 research, older language pilot and Rattle/AnTT feasibility work. Those remain on the original research branches and retain their own review gates. The 238 tests from the broader stack are **not** claimed as tests of this narrower checkout. Existing main artwork, documentation and research are unchanged.

## Evidence and limits

- Clean main had no tracked tests or workflows; `unittest discover` found 0 tests. That is not a passing behavioral baseline.
- Extracted code: 137 focused Run 002 tests and 60 direct SX dependency tests passed on Python 3.12. The workflow runs those same suites (197 tests total).
- The adapted workflow generates and verifies both original Freeze 001 and Masked Candidate 001: 30 packets each, separate namespaces, pinned SHA-256s, private keys excluded from operator artifacts. The historical original contains known SX header labels; its artifact is explicitly labeled historical. The masked candidate remains unratified.
- Scoring and comparison report profile 0.3 recheck exact admitted freeze inputs, archived response bytes, full report recomputation and explicit observed settings. These are local integrity checks, not provider authentication or independent gold adjudication.
- Existing exploratory responses and prior packet alignment issues remain historical data, not official trials. No new external responses were obtained, no gold or original fixture rewritten, and no scientific conclusion promoted.
- The grammar and lexicon are experimental; no general semantic equivalence, token efficiency, language superiority or decentralized governance claim follows. The repository licensing proposal is not an adopted license. Broader research, independent protocol approval and actual isolated model trials are still required.

Reproduce from the checkout root:

```sh
python -m unittest discover -s experiments/language/run-002 -p 'test_*.py'
python -m unittest discover -s tests/validation
python experiments/language/run-002/run002_trials.py --repeats 1 --seed 20261217 --output-dir /tmp/noema-run-002-ci
python experiments/language/run-002/run002_masked.py --output-dir /tmp/noema-run002-masked
```

All existing packet, gold and response integrity caveats in the copied Run 002 documents remain applicable. The source manifest records the extraction only, not a mutable future release registry.
