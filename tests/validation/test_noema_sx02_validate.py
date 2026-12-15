import unittest

from tools.noema_sx02_validate import ParseError, ValidationError, parse, validate


VALID = """
(frame
  (profile NOEMA-SX/0.2)
  (context n001)
  (message msg_001)
  (participants a b c)
  (lexicon net_ops_02)
  (acts
    (act act_a01 (speaker a) (op ASSERT)
      (item #c1) (author a)
      (body (pred reduce (theme hf) (scope stg))))
    (act act_b01 (speaker b) (op REPORT)
      (item #c1) (author a) (reporter b)
      (endorse no) (verify unverified))
    (act act_b02 (speaker b) (op ASK) (to c))
    (act act_c01 (speaker c) (op REPLY)
      (to b) (in_reply_to act_b02) (status complete))))
"""


class ParserTests(unittest.TestCase):
    def test_nested_lists_parse(self):
        tree = parse(VALID)
        self.assertEqual(tree[0], "frame")

    def test_unclosed_list_rejected(self):
        with self.assertRaises(ParseError):
            parse("(frame (profile NOEMA-SX/0.2)")

    def test_trailing_input_rejected(self):
        with self.assertRaises(ParseError):
            parse("(frame) (frame)")


class ValidatorTests(unittest.TestCase):
    def test_valid_minimal_frame(self):
        result = validate(parse(VALID))
        self.assertEqual(result["acts"], 4)
        self.assertEqual(result["items"], 1)

    def test_report_author_mismatch_rejected(self):
        bad = VALID.replace("(author a) (reporter b)", "(author c) (reporter b)")
        with self.assertRaisesRegex(ValidationError, "author mismatch"):
            validate(parse(bad))

    def test_reply_must_reference_ask(self):
        bad = VALID.replace("(in_reply_to act_b02)", "(in_reply_to act_missing)")
        with self.assertRaisesRegex(ValidationError, "not an ASK"):
            validate(parse(bad))

    def test_duplicate_item_definition_rejected(self):
        bad = VALID.replace(
            "(act act_b02 (speaker b) (op ASK) (to c))",
            "(act act_dup (speaker b) (op ASSERT) (item #c1) (author b))"
        )
        with self.assertRaisesRegex(ValidationError, "item already defined"):
            validate(parse(bad))

    def test_undeclared_speaker_rejected(self):
        bad = VALID.replace("(speaker c) (op REPLY)", "(speaker d) (op REPLY)")
        with self.assertRaisesRegex(ValidationError, "undeclared speaker"):
            validate(parse(bad))


if __name__ == "__main__":
    unittest.main()
