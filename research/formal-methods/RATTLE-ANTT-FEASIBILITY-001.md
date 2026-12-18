# Rattle / AnTT Feasibility and Integration Plan 001

- **Status:** Experimental research plan; no toolchain installed or proof checked yet.
- **Date:** 2026-12-18
- **Scope:** Evaluate Anthropic's public Rattle and AnTT repository as an optional formal-verification workstream for NOEMA.
- **Decision:** Proceed with a no-cost, isolated feasibility pilot. Do not make Rattle or AnTT a runtime dependency of NOEMA, and do not replace the existing Python implementation.

## 1. Executive decision

Rattle/AnTT is relevant to NOEMA because it offers a way to express machine-checkable specifications and proofs, potentially strengthening confidence in selected semantic invariants and implementation contracts.

The first useful step is **AnTT as an independent proof-checking environment**, not a rewrite of NOEMA in Rattle. AnTT can express algebraic data types, dependent types, equality proofs, and inductive arguments. Rattle adds a Rust-like systems language with contracts and verified compilation paths.

This distinction keeps the experiment cheap and sharply scoped:

1. First establish whether AnTT can express and check a small NOEMA-specific semantic property.
2. Only if that succeeds, evaluate whether a Rattle implementation of a small executable component adds meaningful assurance beyond the existing Python implementation and tests.
3. Keep all existing NOEMA parsers, validators, formats, and experiments operational independently of this toolchain.

## 2. Source facts and constraints

Repository: https://github.com/anthropics/rattle

The upstream README identifies the project as a research preview, not maintained, and not accepting contributions. It explicitly warns that Rattle and AnTT have not been security audited and should not be used for production deployment or verification of untrusted or malicious code.

The repository is licensed Apache-2.0, subject to the repository's NOTICE and any folder-specific notices. This is compatible with no-cost experimentation; it does not remove build, compute, maintenance, or security costs.

Documented environment and build constraints:

- AnTT requires Rust via rustup and a C compiler.
- AnTT reports a build time of about 15 minutes and memory use of about 9 GiB.
- The project has been extensively tested on x86-64 Linux; upstream does not vouch for other targets.
- The Rattle compiler is built from source; upstream's root instructions warn that this can take hours.
- Rattle's build workflow uses Bazel and a pinned Rust toolchain.
- The repository contains two distinct skills, one for AnTT proofs and one for Rattle programs. They must be read before writing corresponding source files.

The upstream threat model identifies important trusted components and known holes, including the AnTT kernel, elaborator and cache; frontend lowering; contracts and specifications; the build driver and Bazel; the machine model; stale-cache hazards; misleading contracts; and known frontend miscompilations. A proof establishes a theorem relative to its formal statement and trusted base. It does not prove that the formal statement captures the intended NOEMA semantics.

## 3. Integration boundary

Rattle/AnTT will be an **optional research tool**, not a dependency of the NOEMA language or runtime.

- No Rattle compiler dependency in the Python parser, validators, packet generator, or scoring tools.
- No replacement of Python code or current CI.
- No paid APIs, hosted compute, or commercial services.
- No unbounded builds or background jobs.
- No production-security claims based on this research preview.
- No changes to frozen Run 002 gold targets or raw model outputs.
- No requirement for external model providers or private chain-of-thought.
- Any future vendored or copied code must retain applicable license and NOTICE material; initial work should prefer a separate upstream checkout and original NOEMA proof files.

The proof artifacts should be independently checkable and should state their assumptions, imported axioms, toolchain revision, command, and result.

## 4. Proposed pilot: preserve the two scopes in observation descriptions

Use the existing Run 002 B1/B2 contrast as the first semantic target. These cases distinguish:

- the interval in which the described event occurred; and
- the interval in which the observation act occurred or was recorded.

The source corpus intentionally contrasts these attachments. The proof model must preserve them as separate typed fields and must not silently swap, merge, or infer equality between them.

### Formal target

Define a minimal typed model with distinct fields for:

- observer identity;
- observed proposition/event description;
- event interval;
- observation/recording interval.

Then aim to check these properties:

1. **Round-trip preservation:** encoding and decoding the typed observation model preserves each field exactly.
2. **Scope separation:** changing only the event interval changes only the event-interval field in the reconstructed value.
3. **Swap distinguishability:** when the two interval values differ, the B1-style and B2-style attachments are not equal.
4. **No implicit identity:** the model does not introduce persistent event identity or event co-reference that the source does not provide.

These are deliberately bounded representation properties. They do not prove that a model understands the natural-language inputs, that the chosen gold interpretation is correct, or that NOEMA has achieved cross-model semantic fidelity.

### Acceptance criteria

The pilot is a success only if:

- the project builds using free local tooling on an available supported environment;
- the source files contain no admitted holes or unapproved axioms;
- the complete project check exits successfully;
- the exact commands and toolchain revision are recorded;
- a fresh-cache recheck is performed for the final theorem where the tool supports it;
- the proof statement is reviewed against the B1/B2 source fixtures and their adjudicated targets;
- limitations and any trusted assumptions are documented.

A failed build, unsupported host, unclosed goal, or mismatch between the formal statement and the intended semantics is a valid negative result. Do not weaken the theorem to obtain a pass.

## 5. Staged execution

### Stage 0 — Environment feasibility

- Inspect the available local environment for architecture, OS, memory, disk, Rust/rustup, C compiler, Bazel, and network availability.
- Do not install or compile anything until resource suitability is known.
- If the current environment is unsupported or lacks sufficient memory, stop and document the blocker rather than paying for compute.

### Stage 1 — AnTT-only proof

- Read the upstream AnTT skill and primer.
- Create a self-contained, separate AnTT project containing the minimal observation model and the four properties above.
- Use only definitions and proved lemmas; do not introduce axioms, admitted holes, or native extensions unless explicitly justified and disclosed.
- Run the full project check and a no-cache check for the final result.
- Record exact outputs and hashes of the proof files.

### Stage 2 — Rattle feasibility

Proceed only if Stage 1 succeeds and local resources remain sufficient.

- Read the upstream Rattle skill and guide.
- Select a small executable transformation corresponding to the proven observation model.
- Implement a Rattle function with explicit contracts.
- Check whether the contracts can express the same preservation properties.
- Compare the assurance gained with the added compiler/build complexity.

### Stage 3 — Decision

Choose one outcome based on evidence:

- **Adopt as optional verification tool** if the proof is useful, reproducible, and maintainable at no cost.
- **Keep AnTT-only** if it provides value but the Rattle compiler's build or complexity is disproportionate.
- **Defer or reject** if environment constraints, proof expressiveness, trust limitations, or maintenance cost outweigh the benefit.

## 6. What this does and does not establish

A successful AnTT proof establishes that a term inhabits the stated type under the checker and its trusted base. A successful Rattle verification establishes the specified properties of the relevant lowered program under Rattle's documented assumptions and trusted components.

Neither result by itself establishes:

- that the formal model is the correct interpretation of NOEMA;
- that a natural-language or SX message has been mapped to the correct formal value;
- that a decoder preserves meaning across different AI models;
- that the entire NOEMA implementation is verified;
- that Rattle/AnTT is safe for production or adversarial inputs.

The blind decoder experiment remains independent and continues unchanged.

## 7. References

- Rattle repository and project status: https://github.com/anthropics/rattle
- Rattle README: https://github.com/anthropics/rattle/blob/main/README.md
- AnTT README and trusted base: https://github.com/anthropics/rattle/blob/main/antt/README.md
- AnTT primer: https://github.com/anthropics/rattle/blob/main/antt/docs/primer.md
- Rattle threat model: https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md
- AnTT skill: https://github.com/anthropics/rattle/blob/main/skills/antt/SKILL.md
- Rattle skill: https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md
- NOEMA Run 002 representation corpus: ../experiments/language/run-002/representations-0.1.json
- NOEMA Run 002 semantic target validator: ../experiments/language/run-002/run002_semantic_target.py
