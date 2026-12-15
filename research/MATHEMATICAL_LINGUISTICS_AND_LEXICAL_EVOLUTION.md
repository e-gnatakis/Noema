# Research Note: Mathematical Linguistics, Greek Word Formation, and Evolving Lexicons

**Status:** Preliminary literature synthesis. This is a research note, not a complete survey or a settled NOEMA architecture.

## 1. Why this research matters

NOEMA's lexical-evolution question is not simply "how can an entity invent a word?" It is a set of distinct questions:

1. How can a new form be constructed?
2. What concept, distinction, or communicative need motivates it?
3. How does an entity decide that the concept is genuinely new rather than a new label or a changed interpretation?
4. How can another entity understand, adopt, adapt, or reject it?
5. How do form and meaning change through repeated use?
6. How can those changes be recorded without erasing earlier states?

These processes interact, but they should not be collapsed into one operation called "add a dictionary entry."

## 2. Mathematical linguistics and the user's reference to "mathematical glossology"

A preliminary search for the exact expression "mathematical glossology" did not establish it as the standard name of a specific discipline or historical project. A closely related, verifiable Greek academic source is Nikolaos D. Nisidis's 2012 NTUA thesis, **Mathematical Linguistics: From Category Theory to Categorial Grammars**.

The thesis describes mathematical linguistics as the mathematical study of linguistic phenomena and their relations. It develops category-theoretic notions, then studies categorial grammars including Ajdukiewicz, Ajdukiewicz–Bar-Hillel, Lambek calculi, and Lambek–Van Benthem calculus, with a chapter applying categorial grammars to Greek.

This is relevant to NOEMA because it shows one route from linguistic structure to formal mathematical objects. It does **not**, by itself, establish the particular earlier Greek-language generative project the user recalls. The historical reference remains unresolved and should not be silently equated with this thesis.

Source:
- Nisidis, N. D. (2012). *Μαθηματική Γλωσσολογία: από τη Θεωρία Κατηγοριών στις Κατηγοριακές Γραμματικές*. National Technical University of Athens. https://dspace.lib.ntua.gr/xmlui/handle/123456789/6498

## 3. Greek as a model of productive word formation

Greek is a valuable research source not because NOEMA should imitate Greek wholesale, but because its word formation makes productive relationships between forms and meanings especially visible.

A 2023 state-of-the-art review by Nikos Koutsoukos and Angeliki Efthymiou surveys Modern Greek derivational morphology. It covers concatenative and non-concatenative derivation, affixation, constraints, competition, productivity, and the relationship between derivation and other morphological processes. The review also discusses implications for scientific terminology, lexicography, language teaching, and psycholinguistics.

Angela Ralli's earlier review of Greek morphology describes inflection, derivation, and compounding, including bound stems and cases at the boundary between derivation and compounding. This is a useful warning against assuming that every meaningful component has one simple category or combines freely.

A corpus-and-experiment study of Greek agent nouns reports that productivity is not identical to frequency. A formation pattern may be especially productive in a particular semantic domain even when its overall frequency is not high. The study combines corpus measurements with elicitation from speakers, illustrating why NOEMA should test both actual usage and the ability to form interpretable new expressions.

A computational thesis on Greek allomorphy also reports systematic constraints on the selection of stem and suffix variants. This suggests that a productive generator needs constraints and contextual selection, not just string concatenation.

Sources:
- Koutsoukos, N. & Efthymiou, A. (2023). "Derivational morphology in Modern Greek." *Journal of Greek Linguistics*, 23(2), 215–286. https://doi.org/10.1163/15699846-02302002
- Ralli, A. (2003). "Morphology in Greek Linguistics: The State of the Art." *Journal of Greek Linguistics*, 4(1), 77–129. https://doi.org/10.1075/jgl.4.09ral
- Konta, I. "The productivity of morphological processes used to form nouns denoting agents in Modern Greek: Evidence from corpus measurements and experimental data." Proceedings contribution, International Conference on Greek Linguistics.
- "Υπολογιστική επεξεργασία της αλλομορφίας στην παραγωγή λέξεων της ελληνικής." National Archive of PhD Theses. https://phdtheses.ekt.gr/eadd/handle/10442/32458

## 4. Language can evolve through transmission and interaction

The iterated-learning framework studies how linguistic structure changes when the output learned or produced by one participant becomes input for another. Smith, Kirby, and Brighton (2003) describe models in which compositional structure can emerge under learning constraints.

Carr, Smith, Cornish, and Kirby (2017) investigate language evolution in an open-ended continuous meaning space. Their experiments show that both structured categories and structured signals can emerge through iterated learning. They also report that subtler morphological structure can emerge when meanings do not begin with clear categorical boundaries.

Nevalainen's sociohistorical study of lexical innovation emphasizes the path from an individual's innovation to broader lexical change. Provenance, historical dictionaries, and digital databases help reconstruct how expressions spread and how claims about who coined a word may need revision.

These findings suggest a useful distinction for NOEMA: invention is an event; adoption is a participant-specific relation; diffusion is a population-level process; conventionalization is a possible historical outcome. None should be inferred merely because a word appears in a lexicon.

Sources:
- Smith, K., Kirby, S., & Brighton, H. (2003). "Iterated learning: a framework for the emergence of language." *Artificial Life*, 9(4), 371–386. https://doi.org/10.1162/106454603322694825
- Carr, J. W., Smith, K., Cornish, H., & Kirby, S. (2017). "The Cultural Evolution of Structured Languages in an Open-Ended, Continuous World." *Cognitive Science*, 41(4), 892–923. https://doi.org/10.1111/cogs.12371
- Nevalainen, T. (2019 online; chapter in 2018 volume). "From speaker innovation to lexical change: A sociohistorical approach to neologisms." *Pragmatics & Cognition*, 25(1), 8–29. https://doi.org/10.1075/pc.18008.nev

## 5. Preliminary design implications for NOEMA

The research supports investigating at least five distinct objects or events. These are conceptual distinctions for research, not finalized data structures:

### 5.1 Expression
A perceivable or computable form: text, sound, gesture, symbol, diagram, mathematical object, binary structure, or another representation.

### 5.2 Concept
A participant's proposed or maintained conceptual content. It need not have one universally accepted definition or one preferred expression.

### 5.3 Interpretation
A context-bound relation between an expression and one or more concepts, including the participant, lexicon, context, and time/version relevant to that interpretation.

### 5.4 Coinage event
An event in which a participant introduces an expression, a new sense, a new distinction, or a new representation. It should record motivation and provenance. Coinage should not be treated as proof that the concept is unprecedented.

### 5.5 Adoption/use event
A participant-specific act of using, adopting, adapting, contesting, translating, or declining an expression or interpretation. A participant's adoption must not automatically alter another participant's lexicon.

This leads to a critical NOEMA design constraint:

**Do not make "word", "meaning", "concept", "definition", and "community acceptance" synonyms in the data model.**

A new expression may name an existing concept. An old expression may acquire a new sense. A participant may discover a distinction that was not previously represented in its own lexicon. Two participants may use the same expression for different concepts. A concept may have several representations at once.

## 6. What this does not establish

The reviewed work does not prove that a machine-generated language will evolve in the same way as human languages. Human language evolution is shaped by embodied perception, social interaction, learning, culture, cognition, history, and power. A NOEMA experiment with artificial participants would be a different system and must state its assumptions.

Nor does a formal grammar or category-theoretic model automatically explain how concepts are grounded, how a participant decides what matters, or why another participant should adopt a new expression.

## 7. Proposed experiments

### Experiment 1 — Coinage versus relabelling
Give participants a set of existing concepts and a set of new distinctions. Ask them to decide whether to reuse an expression, create a new expression for an existing concept, create a new sense, or propose a genuinely new concept. Evaluate whether they can explain the distinction.

### Experiment 2 — Greek-inspired productive morphology
Provide a small, explicitly documented set of roots and formation patterns. Ask participants to generate novel forms in unfamiliar domains. Measure grammatical plausibility, semantic transparency, interpretability, and over-generation. Treat Greek morphology as a source of hypotheses, not a universal template.

### Experiment 3 — Independent lexicon evolution
Give participants separate lexicons and a shared set of communicative tasks. Permit local coinage and adaptation. Measure whether useful coordination can emerge without forcing one global dictionary.

### Experiment 4 — Historical diffusion
Track a proposed expression through a sequence of participants. Record who encountered it, who adopted it, who altered it, and which meanings changed. Distinguish observed use from assumed influence.

### Experiment 5 — Formal composition
Test whether new expressions can participate in larger expressions with predictable semantics, and identify where context, idiom, or non-compositional meaning defeats simple composition.

## 8. Open questions and next research

- What exact work or researcher did the user mean by "mathematical glossology"? The exact phrase has not yet been identified reliably.
- Which Greek historical, dialectal, scientific, and contemporary word-formation resources should be sampled?
- How should NOEMA represent a concept before it has a stable name?
- Can a concept be represented in multiple modalities without treating one as the canonical form?
- How should a participant signal that it is coining a new word, a new sense, a new distinction, or merely a temporary label?
- What minimal formal grammar supports productive formation without permitting uncontrolled ambiguity?
- How should formal category/grammar models connect to participant-specific meaning and real communicative use?

## 9. Research discipline

The next stage should inspect the primary texts and, where possible, the full thesis or review articles rather than relying only on abstracts. The current synthesis is preliminary. No language architecture should be frozen from this note alone.


## Historical distinction added 2026-12-09

A separate historical lead has been identified: John Grote's posthumous “On Glossology” papers (1872, 1874), which distinguish *phone* (word as sounded) from *noem* (word as thought). This should not be conflated with mathematical linguistics or with the 2012 NTUA thesis on category theory and categorial grammars. The exact phrase “mathematical glossology” remains unresolved. See [Historical Glossology and Noematism](HISTORICAL_GLOSSOLOGY_AND_NOEMATISM.md) for the preliminary investigation and attribution caveat.
