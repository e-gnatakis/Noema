import unittest

from noema.dialogue import DialogueAct, DialogueFrame, Proposition, ConceptRef
from evaluate import load_dataset
from relay import RelayError, SemanticRelayExperiment


class SemanticRelayExperimentTests(unittest.TestCase):
    def setUp(self):
        self.dataset = load_dataset()
        self.experiment = SemanticRelayExperiment(self.dataset)
        self.case = self.dataset["cases"][0]

    @staticmethod
    def frame(speaker_id="sender-a"):
        return DialogueFrame(
            id="relay-frame-1",
            speaker_id=speaker_id,
            act=DialogueAct.ASSERTION,
            proposition=Proposition(ConceptRef("permission", "en")),
        )

    def start(self):
        return self.experiment.begin_round(
            self.case["id"], "sender-a", "receiver-b"
        )

    def test_sender_receives_source_and_context_but_not_gold(self):
        task = self.start()
        self.assertEqual(task.source, self.case["source"])
        self.assertEqual(task.context, self.case["context"])
        self.assertFalse(hasattr(task, "case_id"))
        self.assertFalse(hasattr(task, "gold"))
        self.assertFalse(hasattr(task, "candidate_noema_frame"))

    def test_receiver_gets_frame_without_source_context_or_gold(self):
        task = self.start()
        packet = self.experiment.submit_frame(
            task.round_id, "sender-a", self.frame()
        )
        self.assertEqual(packet.receiver_id, "receiver-b")
        self.assertEqual(packet.frame["speaker_id"], "sender-a")
        self.assertFalse(hasattr(packet, "case_id"))
        self.assertFalse(hasattr(packet, "source"))
        self.assertFalse(hasattr(packet, "context"))
        self.assertFalse(hasattr(packet, "gold"))

    def test_receiver_cannot_submit_before_sender_frame(self):
        task = self.start()
        with self.assertRaises(RelayError):
            self.experiment.submit_prediction(
                task.round_id, "receiver-b", dict(self.case["gold"])
            )

    def test_only_assigned_sender_can_submit_frame(self):
        task = self.start()
        with self.assertRaises(RelayError):
            self.experiment.submit_frame(
                task.round_id, "impostor", self.frame("impostor")
            )

    def test_frame_speaker_claim_must_match_assigned_sender(self):
        task = self.start()
        with self.assertRaises(RelayError):
            self.experiment.submit_frame(
                task.round_id, "sender-a", self.frame("someone-else")
            )

    def test_sender_cannot_submit_two_frames_for_one_round(self):
        task = self.start()
        self.experiment.submit_frame(task.round_id, "sender-a", self.frame())
        with self.assertRaises(RelayError):
            self.experiment.submit_frame(task.round_id, "sender-a", self.frame())

    def test_only_assigned_receiver_can_submit_reconstruction(self):
        task = self.start()
        self.experiment.submit_frame(task.round_id, "sender-a", self.frame())
        with self.assertRaises(RelayError):
            self.experiment.submit_prediction(
                task.round_id, "impostor", dict(self.case["gold"])
            )

    def test_gold_is_withheld_until_receiver_commits_prediction(self):
        task = self.start()
        self.experiment.submit_frame(task.round_id, "sender-a", self.frame())
        with self.assertRaises(RelayError):
            self.experiment.reveal_after_scoring(task.round_id)

    def test_exact_reconstruction_scores_perfectly_and_then_reveals_gold(self):
        task = self.start()
        self.experiment.submit_frame(task.round_id, "sender-a", self.frame())
        score = self.experiment.submit_prediction(
            task.round_id, "receiver-b", dict(self.case["gold"])
        )
        self.assertEqual(score.overall_field_accuracy, 1.0)
        self.assertTrue(score.case_exact_match)
        revealed = self.experiment.reveal_after_scoring(task.round_id)
        self.assertEqual(revealed["gold"], self.case["gold"])
        self.assertEqual(revealed["prediction"], self.case["gold"])

    def test_missing_reconstruction_fields_are_penalised(self):
        task = self.start()
        self.experiment.submit_frame(task.round_id, "sender-a", self.frame())
        score = self.experiment.submit_prediction(
            task.round_id, "receiver-b", {}
        )
        self.assertEqual(score.overall_field_accuracy, 0.0)
        self.assertFalse(score.case_exact_match)

    def test_receiver_can_submit_only_once(self):
        task = self.start()
        self.experiment.submit_frame(task.round_id, "sender-a", self.frame())
        self.experiment.submit_prediction(
            task.round_id, "receiver-b", dict(self.case["gold"])
        )
        with self.assertRaises(RelayError):
            self.experiment.submit_prediction(
                task.round_id, "receiver-b", dict(self.case["gold"])
            )

    def test_sender_and_receiver_must_be_distinct(self):
        with self.assertRaises(RelayError):
            self.experiment.begin_round(self.case["id"], "same", "same")

    def test_unknown_case_is_rejected(self):
        with self.assertRaises(RelayError):
            self.experiment.begin_round("missing", "sender", "receiver")


if __name__ == "__main__":
    unittest.main()
