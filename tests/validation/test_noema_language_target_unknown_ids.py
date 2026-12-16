import unittest

from tools.noema_language_target import validate_target


def expression(predicate, **roles):
    return {"predicate": predicate, "roles": roles}


class UnknownIdentifierValidationTests(unittest.TestCase):
    def target_with_unidentified_records(self):
        return {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [
                {
                    "type": "assertion",
                    "act_id": None,
                    "speaker": "a",
                    "item": None,
                    "author": "a",
                    "proposition": expression("observe", event=expression("reduce", theme="hf")),
                },
                {
                    "type": "open_item",
                    "act_id": None,
                    "speaker": "a",
                    "item": None,
                    "author": "a",
                    "proposition": expression("cause", agent="rp_new", effect=expression("reduce", theme="hf")),
                },
            ],
        }

    def test_multiple_source_unidentified_records_validate_without_fake_ids(self):
        result = validate_target(self.target_with_unidentified_records())
        self.assertTrue(result["valid"])
        self.assertEqual(result["records"], 2)

    def test_nested_propositions_are_valid_role_values(self):
        target = self.target_with_unidentified_records()
        result = validate_target(target)
        self.assertTrue(result["valid"])

    def test_known_act_ids_must_still_be_unique(self):
        target = self.target_with_unidentified_records()
        target["records"][0]["act_id"] = "a1"
        target["records"][1]["act_id"] = "a1"
        with self.assertRaisesRegex(ValueError, "duplicate act_id"):
            validate_target(target)

    def test_known_item_ids_must_still_be_unique(self):
        target = self.target_with_unidentified_records()
        target["records"][0]["item"] = "i1"
        target["records"][1]["item"] = "i1"
        with self.assertRaisesRegex(ValueError, "duplicate item"):
            validate_target(target)

    def test_report_cannot_reference_an_unidentified_item(self):
        target = self.target_with_unidentified_records()
        target["records"].append({
            "type": "report",
            "act_id": "r1",
            "speaker": "a",
            "item": None,
            "author": "a",
            "reporter": "a",
            "endorsement": False,
            "verification": "unverified",
        })
        with self.assertRaisesRegex(ValueError, "previously defined item"):
            validate_target(target)


if __name__ == "__main__":
    unittest.main()
