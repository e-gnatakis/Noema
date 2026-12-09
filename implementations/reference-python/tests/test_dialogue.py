import json
import unittest
from dataclasses import FrozenInstanceError

from noema.dialogue import (
    Attribution,
    AttributionMode,
    Condition,
    ConditionOperator,
    ConceptRef,
    DialogueAct,
    DialogueFrame,
    DialogueModelError,
    EpistemicStatus,
    Modality,
    Polarity,
    Proposition,
    Reference,
    ReferenceStatus,
    SemanticArgument,
    SenseReference,
    Uncertainty,
    UncertaintyDimension,
)


def make_sense(sense_id="sense-light", gloss_revision="a" * 64):
    return SenseReference(
        lexicon_id="lex-public",
        revision_id=gloss_revision,
        entry_id="entry-light",
        sense_id=sense_id,
    )


def make_proposition(predicate=None):
    return Proposition(
        predicate=predicate or ConceptRef("φως", "el", (make_sense(),)),
        arguments=(SemanticArgument("theme", "light"),),
    )


def make_frame(**overrides):
    values = {
        "id": "frame-1",
        "speaker_id": "participant-a",
        "act": DialogueAct.ASSERTION,
        "proposition": make_proposition(),
    }
    values.update(overrides)
    return DialogueFrame(**values)


class DialogueModelTests(unittest.TestCase):
    def test_question_round_trip_remains_a_question(self):
        frame = make_frame(act=DialogueAct.QUESTION)
        restored = DialogueFrame.from_json(frame.to_json())
        self.assertEqual(restored.act, DialogueAct.QUESTION)
        self.assertEqual(restored, frame)

    def test_speaker_and_reported_source_remain_distinct(self):
        frame = make_frame(
            speaker_id="participant-reporting",
            attribution=Attribution("participant-original", AttributionMode.REPORTED),
            epistemic_status=EpistemicStatus.REPORTED,
        )
        restored = DialogueFrame.from_json(frame.to_json())
        self.assertEqual(restored.speaker_id, "participant-reporting")
        self.assertEqual(restored.attribution.source_participant_id, "participant-original")
        self.assertNotEqual(restored.speaker_id, restored.attribution.source_participant_id)

    def test_conditional_operator_direction_survives_round_trip(self):
        antecedent = make_proposition(ConceptRef("A", "und"))
        consequent = make_proposition(ConceptRef("B", "und"))
        for operator in ConditionOperator:
            with self.subTest(operator=operator):
                frame = make_frame(
                    proposition=None,
                    condition=Condition(operator, antecedent, consequent),
                )
                restored = DialogueFrame.from_json(frame.to_json())
                self.assertEqual(restored.condition.operator, operator)
                self.assertEqual(restored.condition.antecedent, antecedent)
                self.assertEqual(restored.condition.consequent, consequent)

    def test_ambiguous_senses_are_not_silently_selected(self):
        first = make_sense("sense-radiation")
        second = make_sense("sense-insight", "b" * 64)
        concept = ConceptRef("φως", "el", (first, second))
        frame = make_frame(proposition=make_proposition(concept))
        restored = DialogueFrame.from_json(frame.to_json())
        self.assertEqual(len(restored.proposition.predicate.candidates), 2)
        self.assertIsNone(restored.proposition.predicate.selected)

    def test_explicit_sense_selection_must_match_a_candidate(self):
        first = make_sense("sense-radiation")
        second = make_sense("sense-insight", "b" * 64)
        concept = ConceptRef("φως", "el", (first, second), selected=second)
        self.assertEqual(concept.selected, second)
        with self.assertRaises(DialogueModelError):
            ConceptRef("φως", "el", (first,), selected=second)

    def test_unresolved_reference_and_uncertainty_survive_round_trip(self):
        frame = make_frame(
            references=(
                Reference("ref-1", ReferenceStatus.UNRESOLVED, label="the earlier proposal"),
            ),
            uncertainties=(
                Uncertainty(
                    UncertaintyDimension.REFERENCE,
                    "The phrase may refer to either proposal.",
                    ("proposal-a", "proposal-b"),
                ),
            ),
        )
        restored = DialogueFrame.from_json(frame.to_json())
        self.assertEqual(restored.references[0].status, ReferenceStatus.UNRESOLVED)
        self.assertIsNone(restored.references[0].target_id)
        self.assertEqual(
            restored.uncertainties[0].alternatives,
            ("proposal-a", "proposal-b"),
        )

    def test_canonical_json_is_deterministic_and_preserves_unicode(self):
        frame = make_frame()
        encoded = frame.to_json()
        self.assertEqual(encoded, frame.to_json())
        self.assertIn("φως", encoded)
        self.assertEqual(json.loads(encoded), frame.to_dict())

    def test_dialogue_frame_is_immutable(self):
        frame = make_frame()
        with self.assertRaises(FrozenInstanceError):
            frame.speaker_id = "other"


    def test_dialogue_types_are_exported_from_the_package(self):
        from noema import DialogueFrame as PublicDialogueFrame
        self.assertIs(PublicDialogueFrame, DialogueFrame)

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaises(DialogueModelError):
            DialogueFrame.from_json('{"id":"one","id":"two"}')

    def test_non_standard_json_constants_are_rejected(self):
        with self.assertRaises(DialogueModelError):
            DialogueFrame.from_json('{"value":NaN}')

    def test_unknown_top_level_fields_are_rejected(self):
        value = make_frame().to_dict()
        value["private_reasoning"] = "must not be accepted"
        with self.assertRaises(DialogueModelError):
            DialogueFrame.from_dict(value)

    def test_raw_source_text_is_not_part_of_the_frame_schema(self):
        value = make_frame().to_dict()
        value["source_text"] = "private conversation"
        with self.assertRaises(DialogueModelError):
            DialogueFrame.from_dict(value)

    def test_unknown_enum_values_are_rejected(self):
        value = make_frame().to_dict()
        value["act"] = "maybe"
        with self.assertRaises(DialogueModelError):
            DialogueFrame.from_dict(value)

    def test_invalid_nested_object_is_rejected_as_domain_error(self):
        value = make_frame().to_dict()
        value["proposition"] = {"predicate": [], "arguments": []}
        with self.assertRaises(DialogueModelError):
            DialogueFrame.from_dict(value)

    def test_duplicate_sense_candidates_are_rejected(self):
        first = make_sense()
        with self.assertRaises(DialogueModelError):
            ConceptRef("φως", "el", (first, first))

    def test_exactly_one_of_proposition_and_condition_is_required(self):
        with self.assertRaises(DialogueModelError):
            make_frame(proposition=None, condition=None)
        with self.assertRaises(DialogueModelError):
            make_frame(condition=Condition(
                ConditionOperator.IF, make_proposition(), make_proposition()
            ))

    def test_malformed_json_is_rejected_as_domain_error(self):
        with self.assertRaises(DialogueModelError):
            DialogueFrame.from_json('{"schema_version":')

    def test_oversized_json_is_rejected_before_parsing(self):
        with self.assertRaises(DialogueModelError):
            DialogueFrame.from_json(" " * 1_000_001)

    def test_private_internal_state_fields_are_not_accepted(self):
        value = make_frame().to_dict()
        value["internal_state"] = {"hidden": True}
        with self.assertRaises(DialogueModelError):
            DialogueFrame.from_dict(value)


if __name__ == "__main__":
    unittest.main()
