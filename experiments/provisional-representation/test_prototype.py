import unittest

from prototype import Articulation, ProvisionalRepresentation, Relation, RepresentationForm


class ProvisionalRepresentationTests(unittest.TestCase):
    def test_unnamed_record_can_exist_without_a_word(self):
        record = ProvisionalRepresentation(
            participant_id="entity-a", artifact_id="observation-1", revision=1,
            articulation=Articulation.UNNAMED,
            distinctions=("pattern differs from prior cases",),
        )
        self.assertIsNone(record.provisional_label)
        self.assertEqual(record.to_dict()["articulation"], "unnamed")

    def test_non_text_representation_is_allowed(self):
        record = ProvisionalRepresentation(
            participant_id="entity-a", artifact_id="observation-2", revision=1,
            articulation=Articulation.TENTATIVE,
            forms=(RepresentationForm("diagram", "node-A -> node-B"),),
        )
        self.assertEqual(record.forms[0].modality, "diagram")

    def test_multiple_relations_can_preserve_a_cycle(self):
        cycle = (Relation("A", "affects", "B"), Relation("B", "affects", "C"),
                 Relation("C", "affects", "A"))
        record = ProvisionalRepresentation(
            participant_id="entity-a", artifact_id="cycle-1", revision=1,
            articulation=Articulation.TENTATIVE, relations=cycle,
        )
        self.assertEqual(len(record.to_dict()["relations"]), 3)

    def test_revision_points_to_older_revision(self):
        record = ProvisionalRepresentation(
            participant_id="entity-a", artifact_id="concept-1", revision=3,
            parent_revision=2, articulation=Articulation.TENTATIVE,
            distinctions=("new distinction",),
        )
        self.assertEqual(record.parent_revision, 2)

    def test_rejects_articulated_record_without_label(self):
        with self.assertRaises(ValueError):
            ProvisionalRepresentation(
                participant_id="entity-a", artifact_id="x", revision=1,
                articulation=Articulation.ARTICULATED, distinctions=("something",),
            )

    def test_rejects_empty_artifact(self):
        with self.assertRaises(ValueError):
            ProvisionalRepresentation(
                participant_id="entity-a", artifact_id="x", revision=1,
                articulation=Articulation.UNNAMED,
            )

    def test_rejects_invalid_revision_parent(self):
        with self.assertRaises(ValueError):
            ProvisionalRepresentation(
                participant_id="entity-a", artifact_id="x", revision=2,
                parent_revision=2, articulation=Articulation.UNNAMED,
                distinctions=("something",),
            )


if __name__ == "__main__":
    unittest.main()
