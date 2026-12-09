# Research Note: Existing Models for Lexicons, Concepts, and Provenance

**Status:** Initial standards and prior-art scan; not an exhaustive literature review.

## 1. Why this review exists

NOEMA should not reinvent established lexical-resource and knowledge-representation machinery. Its potential contribution must be evaluated against existing models, then built through interoperability or clearly justified extensions.

## 2. Relevant work

### ISO 24613 — Lexical Markup Framework (LMF)

ISO 24613-1:2024 defines a core metamodel for monolingual and multilingual lexical resources. The broader LMF family includes extensions for machine-readable dictionaries, etymology, serialization, and syntax/semantics.

**Implication:** NOEMA's lexical-entry and sense structures should be compared with LMF before their fields are frozen. LMF is a likely interchange target, not something to replace casually.

Reference: https://www.iso.org/standard/82014.html

### W3C SKOS

SKOS provides a data model for sharing and linking knowledge-organization systems. It supports identified concepts, labels, notes, concept schemes, hierarchical relations, associative relations, and mappings between schemes.

**Implication:** NOEMA should distinguish lexical forms from concepts and should investigate mapping local/community concepts to SKOS concept identifiers. SKOS does not by itself define the complete participant-relative interpretation model proposed here.

Reference: https://www.w3.org/TR/skos-reference/

### OntoLex-Lemon

OntoLex-Lemon models lexical entries and their relation to ontologies, including lexical senses, syntax-semantics interfaces, decomposition, variation, translation, and linguistic metadata. It is a W3C Community Group report, not a W3C Recommendation.

**Implication:** The draft's entry/sense split is established prior art. NOEMA's research should focus on what additional semantics are needed for participant-owned lexicons, explicit context views, plural interpretation, and voluntary shared conventions—not claim that multiple senses or lexical/ontological separation are new.

References:
- https://ontolex.github.io/ontolex/specification.html
- https://www.w3.org/2016/05/ontolex/

### W3C PROV-DM

PROV-DM models provenance through entities, activities, agents, and relations such as derivation, attribution, and association.

**Implication:** A pair of strings (source, recorded_by) is only a placeholder. A mature NOEMA provenance model should be able to represent who asserted or revised a sense, which source or activity informed it, and how one version derives from another. Reuse or map to PROV rather than inventing a disconnected provenance vocabulary.

Reference: https://www.w3.org/TR/prov-dm/

## 3. What the current prototype does—and does not—claim

The experimental model contains versioned lexicons, lexical entries, multiple senses, provenance placeholders, declared context views, and explicit candidate selection.

These are not individually novel inventions. They are a small integration experiment intended to make one project hypothesis executable:

> A participant can consult multiple authorized lexicons and retain several candidate interpretations without the system silently selecting one.

The prototype does not yet demonstrate a new theory of meaning, natural-language understanding, negotiated semantics, or a complete language feature.

## 4. Next research tasks

1. Compare the draft data model field-by-field with ISO 24613-1:2024 and the relevant LMF extensions.
2. Map lexical entries, senses, concept references, and translation relations to OntoLex-Lemon.
3. Determine whether SKOS concept schemes can represent community vocabularies without forcing false equivalence.
4. Replace placeholder provenance with a model that can map to PROV-DM.
5. Review WordNet and contemporary lexical-semantic resources for sense relations and lexical coverage.
6. Study computational morphology and diachronic lexicography, especially Greek inflection, derivation, compounds, and semantic change.
7. Define test tasks where plural, participant-relative lexicons provide measurable benefits over a shared dictionary or ontology.

## 5. Initial conclusion

The strongest near-term engineering path is interoperability-first: preserve NOEMA's participant/context model as a thin semantic layer while mapping established lexical and provenance structures where possible. Any genuinely distinctive feature must survive comparison with these standards and be demonstrated through tests and use cases.
