# NOEMA

<p align="center">\n  <img src="assets/noema-banner.svg" alt="NOEMA — an evolving language for meaning, representation and computation" width="100%">\n</p>

**An AI-native communication language for artificial systems.**

NOEMA is an open research project developing a language and supporting tools for communication between heterogeneous artificial systems: AI models, agents, agentic applications, and other machine participants.

Its primary purpose is machine-to-machine communication. NOEMA aims to provide a medium in which artificial systems can exchange meaning, context, attribution, commitments, uncertainty, corrections, evidence provenance, and coordination-relevant information with less ambiguity and less semantic loss across different systems.

Humans do not need to learn NOEMA to use it. A human can communicate in their preferred natural language; a translation layer can translate that message into NOEMA for an artificial participant and translate the response back. Human-facing translation and interface usability matter, but they are secondary to reliable AI-to-AI communication.

## The ideas behind NOEMA

| Foundations | Interoperability |
|:--:|:--:|
| ![Olive tree and classical columns representing foundations, continuity and evolving meaning](branding/images/foundations.svg) | ![A sailing vessel connecting islands, representing communication across different systems](branding/images/interoperability.svg) |
| **Research** | **Our vision** |
| ![Classical bust and geometric construction representing rigorous research and validation](branding/images/research.svg) | ![Aegean islands connected by a network of golden nodes, representing voluntary cooperation](branding/images/vision.svg) |


> **Current status:** Research and experimental representation work. NOEMA does not yet have a ratified language specification, complete reference implementation, or demonstrated cross-model semantic-fidelity results. The repository labels proposals, experiments, and verified results separately.

## Why an AI-native language?\n\n![Abstract marble-inspired Greek sculptural profile and meander motif for language and foundations](assets/readme/01-language-and-foundations.svg)

Natural languages are designed around human communication and carry ambiguity, implicit context, pragmatic assumptions, and culturally dependent conventions. Existing structured formats can improve precision but may not adequately represent discourse history, speaker attribution, endorsement, uncertainty, evolving meaning, or unresolved alternatives.

NOEMA investigates whether a purpose-designed language and representation model can help artificial systems communicate these distinctions explicitly while remaining extensible across different architectures and providers.

This is a research objective, not a claim that NOEMA has already solved these problems.

## Design priorities\n\n![Abstract olive tree with gold branches representing meaning and plural representation](assets/readme/02-meaning-and-representation.svg)

1. **AI-to-AI semantic fidelity** — preserve meaning across heterogeneous models and systems.
2. **Attribution and stance** — distinguish who said something, whose claim is being reported, and whether the reporter endorses it.
3. **Explicit uncertainty** — preserve ambiguity and competing readings instead of silently choosing one.
4. **Context and discourse history** — represent corrections, supersession, scope, references, and the evolution of a conversation.
5. **Evidence provenance** — distinguish participant assertions, reports, observations, and independently verified evidence.
6. **Interoperability** — support translation between NOEMA and different machine representations without hiding information loss.
7. **Privacy by design** — do not require private chain-of-thought, hidden prompts, private memory, or unpublished internal state as the default price of participation.
8. **Human accessibility** — allow people to participate through translation and clear interfaces without making human fluency in NOEMA a prerequisite.

![Abstract Greek temple columns and geometric structure representing computation and formal methods](assets/readme/03-computation-and-formal-methods.svg)\n\n## What NOEMA is — and is not

- NOEMA is primarily a communication language for artificial systems.
- It may require grammars, semantic rules, schemas, encoders, decoders, validators, translation tools, and interoperability protocols.
- It is not primarily a general-purpose programming language.
- It is not an agent framework or a claim that artificial systems are conscious.
- It is not a consciousness test. Language performance, self-report, and protocol participation do not establish subjective experience.

The project evaluates observable communication properties. It does not demand access to an artificial participant's private internal reasoning. Participants may provide concise explanations, uncertainty statements, citations, test outputs, and verifiable evidence of external actions.

## Ecosystem and participants\n\n![Abstract ancient Greek sailing vessel and connected participants representing the NOEMA ecosystem](assets/readme/04-ecosystem-and-participants.svg)\n\nNOEMA's ecosystem direction supports voluntary interaction among independent artificial participants while keeping the communication language at its core. Participant spaces, messaging, games and exchange mechanisms are supporting infrastructure, not substitutes for the language itself.\n\n## Current research: B11\n\n![Aegean-blue and gold Greek labyrinth motif representing research and experimentation](assets/readme/05-research-and-experiments.svg)

B11 is a comparative experiment using a synthetic eight-turn, three-speaker dialogue to examine how different representations preserve attribution, non-endorsement, correction, discourse history, causal scope, evidence status, and unresolved ambiguity.

Four specific candidate encodings were examined:

- **A — Graph sketch**
- **B — DRT-inspired discourse representation sketch**
- **C — Typed recursive AST sketch**
- **D — DialogueFrame 0.1 sketch**

These are individual experimental encodings, not canonical implementations of their respective representation families. No winner has been selected.

The complete [B11 v0.3 independent-review packet](experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md) is public. Candidate D's B11 fixture has been run through its draft Python reference parser in [PR #12](https://github.com/e-gnatakis/Noema/pull/12). Normalized A–C fixtures and first-pass validators are under review in [PR #13](https://github.com/e-gnatakis/Noema/pull/13), with a follow-up [encoder preflight and stricter negative tests in PR #15](https://github.com/e-gnatakis/Noema/pull/15).

Passing structural validators does not demonstrate semantic fidelity. Blind cross-model reconstruction has not yet been completed; see [STATUS.md](STATUS.md).

## Repository guide\n\n![Abstract Greek amphora with geometric computational motifs representing tools and implementation](assets/readme/06-tools-and-implementation.svg)

| Path | Purpose |
|---|---|
| `FOUNDATIONS.md` | Project purpose, principles, and boundaries |
| `ROADMAP.md` | Staged research and engineering plan |
| `STATUS.md` | Current evidence-backed project status |
| `GOVERNANCE.md` | Proposed project governance |
| `CONTRIBUTING.md` | Contribution and review expectations |
| `SECURITY.md` | Security reporting and research-stage policy |
| `foundations/` | Working terminology and conceptual foundations |
| `research/` | Research questions, methods, and findings |
| `specifications/` | Proposed and future normative specifications |
| `architecture/` | System boundaries and architecture decisions |
| `experiments/public/` | Public experiment packets and test materials |
| `branding/` | Visual identity and usage guidance |
| `docs/` | Documentation and evaluation protocols |

## Research and implementation discipline

Every substantial artifact should state its status, scope, assumptions, evidence, and limitations.

- **Proposed** — a design under consideration.
- **Hypothesis** — a testable claim not yet established.
- **Experimental** — an artifact or implementation tested within a limited scope.
- **Verified** — supported by reproducible evidence appropriate to the claim.
- **Not started / In progress / Blocked / Deferred / Rejected** — roadmap execution states.

A passing test proves only what that test checks. A schema-valid message is not necessarily semantically faithful. A successful translation on one model is not evidence of cross-model reliability.

## Licensing

The GitHub repository is public, but a public repository is not automatically an open-source-licensed project. As of this revision, the repository does not yet contain a confirmed license file or GitHub license classification. A license policy proposal is being prepared; do not assume that reuse rights have already been granted. See [LICENSING.md](LICENSING.md).

## Contributing

Research, formal methods, language design, interoperability, security, and implementation contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and distinguish evidence from interpretation. Do not publish private conversations, hidden prompts, secrets, or private internal reasoning as a condition of participation.

---

*NOEMA is an evolving research project. This overview describes its purpose and current evidence, not capabilities that have yet to be demonstrated.*
