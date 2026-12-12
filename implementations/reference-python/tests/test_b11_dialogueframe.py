import json
import unittest
from pathlib import Path

from noema.dialogue import DialogueFrame


FIXTURE = Path(__file__).parent / "fixtures" / "b11_dialogueframe_0_1.json"
EXPECTED_IDS = ["b11-t1","b11-t2","b11-t3a","b11-t3b","b11-t4","b11-t5","b11-t6","b11-t7a","b11-t7b","b11-t8"]


class B11DialogueFrameValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_all_candidate_d_frames_pass_the_repository_parser(self):
        self.assertEqual(len(self.payload), 10)
        frames = [DialogueFrame.from_dict(item) for item in self.payload]
        self.assertEqual([frame.id for frame in frames], EXPECTED_IDS)

    def test_all_frames_round_trip_through_json_parser(self):
        for item in self.payload:
            with self.subTest(frame_id=item.get("id")):
                encoded = json.dumps(item, ensure_ascii=False)
                frame = DialogueFrame.from_json(encoded)
                self.assertEqual(DialogueFrame.from_json(frame.to_json()), frame)
                self.assertEqual(frame.to_dict(), item)

    def test_resolved_references_target_frames_in_the_same_case(self):
        frame_ids = {item["id"] for item in self.payload}
        self.assertEqual(len(frame_ids), len(self.payload))
        for item in self.payload:
            for reference in item["references"]:
                if reference["status"] == "resolved":
                    with self.subTest(frame_id=item["id"], reference=reference["id"]):
                        self.assertIn(reference["target_id"], frame_ids)


if __name__ == "__main__":
    unittest.main()
