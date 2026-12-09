import unittest

from noema.semantics import (
    LexicalAdaptation, LexicalAdoption, LexicalContestation, LexicalEntry,
    LexicalProposal, Lexicon, LexiconScope, Provenance, SemanticContext,
    SemanticModelError, Sense, interpret,
)


def make_sense(identifier, gloss):
    return Sense(identifier, gloss, Provenance("test-fixture", "test-suite"))


class SemanticModelTests(unittest.TestCase):
    def setUp(self):
        self.private = Lexicon(
            "lex-a", "participant-a", LexiconScope.PRIVATE, 1,
            (LexicalEntry("entry-a", "φως", "el",
                          (make_sense("sense-a", "visible radiation"),)),),
        )
        self.community = Lexicon(
            "lex-b", "community-b", LexiconScope.COMMUNITY, 1,
            (LexicalEntry("entry-b", "φως", "el",
                          (make_sense("sense-b", "understanding or insight"),)),),
        )
        self.context = SemanticContext("ctx-1", "participant-a", ("lex-a", "lex-b"))

    def test_multiple_meanings_coexist_without_silent_selection(self):
        result = interpret("φως", self.context, (self.private, self.community))
        self.assertTrue(result.is_ambiguous)
        self.assertTrue(result.is_unresolved)
        self.assertEqual({c.sense.id for c in result.candidates},
                         {"sense-a", "sense-b"})

    def test_explicit_resolution_selects_requested_candidate(self):
        result = interpret("φως", self.context, (self.private, self.community))
        self.assertEqual(result.resolve("sense-b").sense.gloss,
                         "understanding or insight")

    def test_duplicate_local_sense_ids_require_qualified_resolution(self):
        other = Lexicon(
            "lex-c", "participant-c", LexiconScope.PUBLIC, 1,
            (LexicalEntry("entry-c", "φως", "el",
                          (make_sense("sense-a", "a different local sense"),)),),
        )
        context = SemanticContext(
            "ctx-duplicate-local-id", "participant-a", ("lex-a", "lex-c")
        )
        result = interpret("φως", context, (self.private, other))

        with self.assertRaises(SemanticModelError):
            result.resolve("sense-a")

        selected = result.resolve(
            "sense-a", lexicon_id="lex-a", entry_id="entry-a"
        )
        self.assertEqual(selected.sense.gloss, "visible radiation")
        self.assertEqual(selected.lexicon_id, "lex-a")

    def test_independent_forks_preserve_both_lexical_evolutions(self):
        base = Lexicon(
            "lex-origin", "participant-origin", LexiconScope.PUBLIC, 4,
            (LexicalEntry("entry-light", "φως", "el",
                          (make_sense("sense-light", "light"),)),),
            parent_revision=3,
        )
        branch_a = Lexicon(
            "lex-participant-a", "participant-a", LexiconScope.PRIVATE, 1,
            (LexicalEntry("entry-light-a", "φως", "el",
                          (make_sense("sense-light-a", "visible electromagnetic radiation"),)),),
            forked_from_lexicon_id="lex-origin",
            forked_from_revision=4,
        )
        branch_b = Lexicon(
            "lex-participant-b", "participant-b", LexiconScope.PRIVATE, 1,
            (LexicalEntry("entry-light-b", "φως", "el",
                          (make_sense("sense-light-b", "a moment of insight"),)),),
            forked_from_lexicon_id="lex-origin",
            forked_from_revision=4,
        )
        context = SemanticContext(
            "ctx-two-forks", "observer", ("lex-participant-a", "lex-participant-b")
        )

        result = interpret("φως", context, (branch_a, branch_b))
        self.assertEqual(
            {candidate.sense.gloss for candidate in result.candidates},
            {"visible electromagnetic radiation", "a moment of insight"},
        )
        self.assertEqual(
            {candidate.lexicon_id for candidate in result.candidates},
            {"lex-participant-a", "lex-participant-b"},
        )
        self.assertEqual(
            {candidate.lexicon_revision for candidate in result.candidates}, {1}
        )
        self.assertEqual(
            result.resolve("sense-light-a", lexicon_id="lex-participant-a").sense.gloss,
            "visible electromagnetic radiation",
        )
        self.assertEqual(
            result.resolve("sense-light-b", lexicon_id="lex-participant-b").sense.gloss,
            "a moment of insight",
        )
        self.assertEqual(branch_a.forked_from_lexicon_id, base.id)
        self.assertEqual(branch_b.forked_from_revision, base.revision)

    def test_fork_origin_fields_must_be_supplied_together(self):
        with self.assertRaises(SemanticModelError):
            Lexicon(
                "lex-bad", "participant", LexiconScope.PRIVATE, 1, (),
                forked_from_lexicon_id="lex-origin",
            )

    def test_lexicon_cannot_fork_from_itself(self):
        with self.assertRaises(SemanticModelError):
            Lexicon(
                "lex-self", "participant", LexiconScope.PRIVATE, 1, (),
                forked_from_lexicon_id="lex-self",
                forked_from_revision=1,
            )

    def test_proposal_adoption_adaptation_and_contestation_coexist(self):
        proposal = LexicalProposal(
            "proposal-1", "participant-a", "φως", "el",
            make_sense("sense-proposed", "a way of making something intelligible"),
        )
        adoption = LexicalAdoption(
            "adoption-1", proposal.id, "participant-b", "lex-b", 2
        )
        adaptation = LexicalAdaptation(
            "adaptation-1", proposal.id, "participant-c", "lex-c", 5,
            make_sense("sense-adapted", "a sudden moment of understanding"),
        )
        contestation = LexicalContestation(
            "contestation-1", proposal.id, "participant-d",
            "The proposed gloss combines two distinctions that should remain separate.",
        )

        self.assertEqual(adoption.proposal_id, proposal.id)
        self.assertEqual(adaptation.proposal_id, proposal.id)
        self.assertEqual(adaptation.adapted_sense.gloss,
                         "a sudden moment of understanding")
        self.assertEqual(contestation.proposal_id, proposal.id)
        self.assertEqual(proposal.proposed_sense.gloss,
                         "a way of making something intelligible")
        # These are independent records; none mutates the source proposal.
        self.assertEqual(proposal.proposed_sense.id, "sense-proposed")

    def test_adoption_requires_a_positive_recorded_revision(self):
        with self.assertRaises(SemanticModelError):
            LexicalAdoption("a", "p", "participant", "lex", 0)

    def test_contestation_requires_a_reason(self):
        with self.assertRaises(SemanticModelError):
            LexicalContestation("c", "p", "participant", " ")

    def test_candidate_records_exact_lexicon_revision(self):
        revised = Lexicon(
            "lex-a", "participant-a", LexiconScope.PRIVATE, 3,
            (LexicalEntry("entry-a", "φως", "el",
                          (make_sense("sense-a", "visible radiation, revised"),)),),
            parent_revision=2,
        )
        context = SemanticContext("ctx-revision", "participant-a", ("lex-a",))
        result = interpret("φως", context, (revised,))
        candidate = result.resolve("sense-a")
        self.assertEqual(candidate.lexicon_id, "lex-a")
        self.assertEqual(candidate.lexicon_revision, 3)
        self.assertEqual(candidate.sense.gloss, "visible radiation, revised")

    def test_unavailable_sense_cannot_be_resolved(self):
        result = interpret("φως", self.context, (self.private, self.community))
        with self.assertRaises(SemanticModelError):
            result.resolve("sense-not-visible")

    def test_context_controls_which_lexicons_are_considered(self):
        context = SemanticContext("ctx-2", "participant-a", ("lex-b",))
        result = interpret("φως", context, (self.private, self.community))
        self.assertEqual([c.sense.id for c in result.candidates], ["sense-b"])

    def test_unknown_term_returns_no_candidates(self):
        result = interpret("άγνωστο", self.context, (self.private, self.community))
        self.assertEqual(result.candidates, ())
        self.assertTrue(result.is_unresolved)


    def test_context_reference_to_missing_lexicon_is_rejected(self):
        context = SemanticContext("ctx-missing", "participant-a", ("not-loaded",))
        with self.assertRaises(SemanticModelError):
            interpret("φως", context, (self.private, self.community))

    def test_duplicate_lexicon_ids_are_rejected(self):
        with self.assertRaises(SemanticModelError):
            interpret("φως", self.context, (self.private, self.private))

    def test_duplicate_sense_ids_in_entry_are_rejected(self):
        with self.assertRaises(SemanticModelError):
            LexicalEntry("entry", "word", "en",
                         (make_sense("same", "one"), make_sense("same", "two")))

    def test_revision_must_be_positive(self):
        with self.assertRaises(SemanticModelError):
            Lexicon("bad", "owner", LexiconScope.PRIVATE, 0, ())

    def test_lexicon_rejects_untyped_scope(self):
        with self.assertRaises(SemanticModelError):
            Lexicon("bad", "owner", "public", 1, ())

    def test_lexicon_rejects_boolean_revision(self):
        with self.assertRaises(SemanticModelError):
            Lexicon("bad", "owner", LexiconScope.PRIVATE, True, ())

    def test_entry_rejects_non_sense_values_cleanly(self):
        with self.assertRaises(SemanticModelError):
            LexicalEntry("entry", "word", "en", ("not-a-sense",))

    def test_duplicate_entry_ids_in_lexicon_are_rejected(self):
        entry = LexicalEntry("same", "word", "en",
                             (make_sense("sense", "meaning"),))
        with self.assertRaises(SemanticModelError):
            Lexicon("lex", "owner", LexiconScope.PRIVATE, 1, (entry, entry))


    def test_provenance_optional_fields_must_be_text(self):
        with self.assertRaises(SemanticModelError):
            Provenance("source", "author", recorded_at=123)

    def test_sense_concept_reference_must_be_text(self):
        with self.assertRaises(SemanticModelError):
            Sense("sense", "gloss", Provenance("source", "author"), concept_ref=[])

    def test_adaptation_requires_a_typed_sense(self):
        with self.assertRaises(SemanticModelError):
            LexicalAdaptation("a", "p", "adapter", "lex", 1, "not-a-sense")

    def test_interpretation_candidate_validates_revision_and_sense(self):
        from noema.semantics import InterpretationCandidate
        with self.assertRaises(SemanticModelError):
            InterpretationCandidate("lex", True, "entry", None, make_sense("s", "g"))
        with self.assertRaises(SemanticModelError):
            InterpretationCandidate("lex", 1, "entry", None, "not-a-sense")

    def test_interpretation_rejects_untyped_candidates(self):
        from noema.semantics import Interpretation
        with self.assertRaises(SemanticModelError):
            Interpretation("word", "context", ("not-a-candidate",))

    def test_resolution_qualifiers_must_be_text_when_supplied(self):
        result = interpret("φως", self.context, (self.private, self.community))
        with self.assertRaises(SemanticModelError):
            result.resolve("sense-a", lexicon_id=[])


if __name__ == "__main__":
    unittest.main()
