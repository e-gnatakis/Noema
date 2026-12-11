"""Execute the B11 Candidate D fixture through the draft 0.1 reference validator.

This is an experiment fixture copied from the public B11 v0.3 packet.
It does not change the dialogue schema or claim semantic adequacy.
"""
import json
from pathlib import Path
import unittest

from noema.dialogue import DialogueFrame


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
FIXTURE = REPOSITORY_ROOT / "experiments" / "validation" / "b11-candidate-d-dialogueframes.json"


class B11CandidateDValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_all_frames_pass_dialogueframe_01_runtime_parser(self):
        frames = [DialogueFrame.from_dict(item) for item in self.payload]
        self.assertEqual(len(frames), 10)
        self.assertEqual(len({frame.id for frame in frames}), 10)

    def test_all_frames_round_trip_through_canonical_json(self):
        for item in self.payload:
            with self.subTest(frame_id=item.get("id")):
                frame = DialogueFrame.from_dict(item)
                restored = DialogueFrame.from_json(frame.to_json())
                self.assertEqual(restored, frame)

    def test_fixture_cross_frame_targets_resolve(self):
        frame_ids = {item["id"] for item in self.payload}
        for item in self.payload:
            for reference in item["references"]:
                if reference["status"] == "resolved":
                    with self.subTest(frame_id=item["id"], target=reference["target_id"]):
                        self.assertIn(reference["target_id"], frame_ids)


if __name__ == "__main__":
    unittest.main()
