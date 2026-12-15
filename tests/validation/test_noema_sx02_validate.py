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
      (item #c1) (author a) (body (pred reduce (theme hf))))
    (act act_b01 (speaker b) (op REPORT)
      (item #c1) (author a) (reporter b)
      (endorse no) (verify unverified))
    (act act_b02 (speaker b) (op ASK) (to c)
      (request (operation clarify)))
    (act act_c01 (speaker c) (op REPLY)
      (to b) (in_reply_to act_b02) (status complete))))
"""

class ParserTests(unittest.TestCase):
    def test_nested_lists_parse(self):
        self.assertEqual(parse(VALID)[0], "frame")
    def test_unclosed_list_rejected(self):
        with self.assertRaises(ParseError):
            parse("(frame (profile NOEMA-SX/0.2)")

    def test_source_character_limit_enforced(self):
        with self.assertRaisesRegex(ParseError, "character limit"):
            parse("(x)", max_source_chars=2)

    def test_token_limit_enforced(self):
        with self.assertRaisesRegex(ParseError, "token limit"):
            parse("(x y)", max_tokens=3)

    def test_nesting_depth_limit_enforced(self):
        with self.assertRaisesRegex(ParseError, "nesting depth"):
            parse("((((x))))", max_depth=2)

    def test_non_text_source_rejected(self):
        with self.assertRaisesRegex(ParseError, "source must be text"):
            parse(None)

    def test_trailing_input_rejected(self):
        with self.assertRaises(ParseError):
            parse("(frame) (frame)")

class ValidatorTests(unittest.TestCase):
    def test_valid_minimal_frame(self):
        result = validate(parse(VALID))
        self.assertEqual(result["acts"], 4)
        self.assertEqual(result["items_defined"], 1)
    def test_report_cannot_forward_reference_item(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act r1 (speaker b) (op REPORT) (item #i) (author a)
              (reporter b) (endorse no) (verify unverified))
            (act a1 (speaker a) (op ASSERT) (item #i) (author a) (body x))))
        """
        with self.assertRaisesRegex(ValidationError, "forward reference"):
            validate(parse(frame))

    def test_adopt_cannot_forward_reference_item(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act d1 (speaker b) (op ADOPT) (item #i) (store local))
            (act a1 (speaker a) (op ASSERT) (item #i) (author a) (body x))))
        """
        with self.assertRaisesRegex(ValidationError, "forward reference"):
            validate(parse(frame))

    def test_deny_cannot_forward_reference_item(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act d1 (speaker b) (op DENY) (target #i) (mode proposition_false))
            (act a1 (speaker a) (op ASSERT) (item #i) (author a) (body x))))
        """
        with self.assertRaisesRegex(ValidationError, "forward reference"):
            validate(parse(frame))


    def test_quote_cannot_reference_its_own_reply_act(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act ask1 (speaker a) (op ASK) (to b) (request (operation clarify)))
            (act reply1 (speaker b) (op REPLY) (to a) (in_reply_to ask1)
              (status complete)
              (quotes (quote (of_act reply1) (fidelity faithful)
                (executes no) (body (status complete)))))))
        """
        with self.assertRaisesRegex(ValidationError, "unknown source act"):
            validate(parse(frame))

    def test_qualification_cannot_forward_reference_item(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act a1 (speaker a) (op ASSERT) (item #host) (author a) (body x))
            (act r1 (speaker b) (op REPORT) (item #host) (author a)
              (reporter b) (endorse no) (verify unverified)
              (qualify (by #later) (to #host)
                (direction qualifier_to_host) (type evidence_limit) (modifies evidence)))
            (act a2 (speaker a) (op ASSERT) (item #later) (author a) (body y))))
        """
        with self.assertRaisesRegex(ValidationError, "qualification references undefined item"):
            validate(parse(frame))

    def test_stray_atom_in_act_rejected(self):
        bad = VALID.replace("(body (pred reduce (theme hf))))",
                            "(body (pred reduce (theme hf))) stray)")
        with self.assertRaisesRegex(ValidationError, "act fields must be parenthesized"):
            validate(parse(bad))


    def test_quote_rejects_stray_atom(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act ask1 (speaker a) (op ASK) (to b) (request (operation clarify)))
            (act reply1 (speaker b) (op REPLY) (to a) (in_reply_to ask1)
              (status complete)
              (quotes (quote stray (of_act ask1) (fidelity faithful)
                (executes no) (body (request clarify)))))))
        """
        with self.assertRaisesRegex(ValidationError, "quote fields must be parenthesized"):
            validate(parse(frame))

    def test_context_registry_imported_item_can_be_reported(self):
        result = validate(parse("""
        (frame (profile NOEMA-SX/0.2) (context n001) (message m2)
          (participants a b) (lexicon l1)
          (acts
            (act report1 (speaker b) (op REPORT) (item #prior) (author a)
              (reporter b) (endorse no) (verify unverified))))
        """), context_registry={
            "context": "n001",
            "items": {"#prior": "a"},
            "acts": {},
            "commitments": {}
        })
        self.assertEqual(result["items_defined"], 0)

    def test_context_registry_rejects_wrong_context(self):
        with self.assertRaisesRegex(ValidationError, "different context"):
            validate(parse(VALID), context_registry={
                "context": "another_context", "items": {}, "acts": {}
            })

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
            "(act act_b02 (speaker b) (op ASK) (to c)\n      (request (operation clarify)))",
            "(act act_dup (speaker b) (op ASSERT) (item #c1) (author b) (body x))")
        with self.assertRaisesRegex(ValidationError, "item already defined"):
            validate(parse(bad))
    def test_undeclared_speaker_rejected(self):
        bad = VALID.replace("(speaker c) (op REPLY)", "(speaker d) (op REPLY)")
        with self.assertRaisesRegex(ValidationError, "undeclared speaker"):
            validate(parse(bad))
    def test_unknown_operation_field_rejected(self):
        bad = VALID.replace("(endorse no)", "(endorse no) (mystery yes)")
        with self.assertRaisesRegex(ValidationError, "unknown REPORT field"):
            validate(parse(bad))
    def test_duplicate_field_rejected(self):
        bad = VALID.replace("(endorse no)", "(endorse no) (endorse yes)")
        with self.assertRaisesRegex(ValidationError, "duplicate REPORT field"):
            validate(parse(bad))
    def test_reply_wrong_recipient_rejected(self):
        bad = VALID.replace("(to b) (in_reply_to act_b02)", "(to a) (in_reply_to act_b02)")
        with self.assertRaisesRegex(ValidationError, "participants do not match"):
            validate(parse(bad))
    def test_supersede_requires_local_prior_commitment(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act x1 (speaker a) (op ASSERT) (item #old) (author a) (body x))
            (act x2 (speaker a) (op ASSERT) (item #new) (author a) (body y))
            (act x3 (speaker a) (op SUPERSEDE) (from #old) (to #new)
              (store local) (retain #old))))
        """
        self.assertEqual(validate(parse(frame))["items_defined"], 2)
    def test_quote_must_be_inert(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act x1 (speaker a) (op ASSERT) (item #i) (author a) (body x))
            (act x2 (speaker a) (op ASK) (to b) (request (operation inspect)))
            (act x3 (speaker b) (op REPLY) (to a) (in_reply_to x2) (status complete)
              (quotes (quote (of_act x1) (fidelity faithful) (executes no)
                (body (speaker a) (op ASSERT) (item #i) (author a) (body x)))))))
        """
        self.assertEqual(validate(parse(frame))["acts"], 3)

    def test_faithful_quote_must_match_source_payload_exactly(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act source1 (speaker a) (op ASSERT) (item #i) (author a) (body x))
            (act ask1 (speaker a) (op ASK) (to b) (request (operation inspect)))
            (act reply1 (speaker b) (op REPLY) (to a) (in_reply_to ask1) (status complete)
              (quotes (quote (of_act source1) (fidelity faithful) (executes no)
                (body (speaker a) (op ASSERT) (item #i) (author a) (body altered)))))) )
        """
        with self.assertRaisesRegex(ValidationError, "does not exactly match source act"):
            validate(parse(frame))

    def test_partial_quote_may_omit_but_not_alter_source_fields(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act source1 (speaker a) (op ASSERT) (item #i) (author a) (body x))
            (act ask1 (speaker a) (op ASK) (to b) (request (operation inspect)))
            (act reply1 (speaker b) (op REPLY) (to a) (in_reply_to ask1) (status partial)
              (quotes (quote (of_act source1) (fidelity partial) (executes no)
                (body (speaker a) (op ASSERT) (item #i) (author a)))))))
        """
        self.assertEqual(validate(parse(frame))["acts"], 3)

    def test_partial_quote_rejects_invented_source_field(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act source1 (speaker a) (op ASSERT) (item #i) (author a) (body x))
            (act ask1 (speaker a) (op ASK) (to b) (request (operation inspect)))
            (act reply1 (speaker b) (op REPLY) (to a) (in_reply_to ask1) (status partial)
              (quotes (quote (of_act source1) (fidelity partial) (executes no)
                (body (speaker a) (op ASSERT) (item #invented)))))))
        """
        with self.assertRaisesRegex(ValidationError, "preserve source item"):
            validate(parse(frame))

    def test_external_quote_requires_verifiable_source_payload(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act ask1 (speaker a) (op ASK) (to b) (request (operation inspect)))
            (act reply1 (speaker b) (op REPLY) (to a) (in_reply_to ask1) (status complete)
              (quotes (quote (of_act prior1) (fidelity faithful) (executes no)
                (body (speaker a) (op ASSERT) (item #i) (author a) (body x)))))))
        """
        registry = {"context":"n001","items":{},"acts":{"prior1":{"speaker":"a","operation":"ASSERT"}}}
        with self.assertRaisesRegex(ValidationError, "payload unavailable"):
            validate(parse(frame), context_registry=registry)



    def test_reply_can_resolve_ask_from_context_registry(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m2)
          (participants a b) (lexicon l1)
          (acts
            (act reply2 (speaker b) (op REPLY) (to a)
              (in_reply_to prior_ask) (status complete))))
        """
        registry = {"context":"n001","items":{},
          "acts":{"prior_ask":{"speaker":"a","operation":"ASK",
            "record":[["speaker","a"],["op","ASK"],["to","b"],["request",["operation","clarify"]]]}},
          "commitments":{}}
        self.assertEqual(validate(parse(frame), context_registry=registry)["acts"], 1)

    def test_clarification_ask_can_resolve_parent_from_context_registry(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m2)
          (participants a b) (lexicon l1)
          (acts
            (act clarify2 (speaker b) (op ASK) (to a)
              (request (operation clarify)) (in_reply_to prior_ask))))
        """
        registry = {"context":"n001","items":{},
          "acts":{"prior_ask":{"speaker":"a","operation":"ASK",
            "record":[["speaker","a"],["op","ASK"],["to","b"],["request",["operation","clarify"]]]}},
          "commitments":{}}
        self.assertEqual(validate(parse(frame), context_registry=registry)["acts"], 1)

    def test_context_ask_without_complete_record_rejected(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m2)
          (participants a b) (lexicon l1)
          (acts
            (act reply2 (speaker b) (op REPLY) (to a)
              (in_reply_to prior_ask) (status complete))))
        """
        registry = {"context":"n001","items":{},
          "acts":{"prior_ask":{"speaker":"a","operation":"ASK"}},
          "commitments":{}}
        with self.assertRaisesRegex(ValidationError, "lacks a complete source record"):
            validate(parse(frame), context_registry=registry)

    def test_external_quote_accepts_exact_context_record(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act ask1 (speaker a) (op ASK) (to b) (request (operation inspect)))
            (act reply1 (speaker b) (op REPLY) (to a) (in_reply_to ask1) (status complete)
              (quotes (quote (of_act prior1) (fidelity faithful) (executes no)
                (body (speaker a) (op ASSERT) (item #i) (author a) (body x)))))))
        """
        registry = {"context":"n001","items":{"#i":"a"},
          "acts":{"prior1":{"speaker":"a","operation":"ASSERT",
            "record":[["speaker","a"],["op","ASSERT"],["item","#i"],["author","a"],["body","x"]]}},
          "commitments":{}}
        self.assertEqual(validate(parse(frame), context_registry=registry)["acts"], 2)

    def test_partial_quote_must_preserve_source_identity_metadata(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act source1 (speaker a) (op ASSERT) (item #i) (author a) (body x))
            (act ask1 (speaker a) (op ASK) (to b) (request (operation inspect)))
            (act reply1 (speaker b) (op REPLY) (to a) (in_reply_to ask1) (status partial)
              (quotes (quote (of_act source1) (fidelity partial) (executes no)
                (body (speaker a) (op ASSERT) (body x)))))))
        """
        with self.assertRaisesRegex(ValidationError, "preserve source item"):
            validate(parse(frame))

    def test_executable_quote_rejected(self):
        frame = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message m1)
          (participants a b) (lexicon l1)
          (acts
            (act x1 (speaker a) (op ASSERT) (item #i) (author a) (body x))
            (act x2 (speaker a) (op ASK) (to b) (request (operation inspect)))
            (act x3 (speaker b) (op REPLY) (to a) (in_reply_to x2) (status complete)
              (quotes (quote (of_act x1) (fidelity faithful) (executes yes)
                (body (speaker a) (op ASSERT) (item #i) (author a) x))))))
        """
        with self.assertRaisesRegex(ValidationError, "executes=no"):
            validate(parse(frame))

if __name__ == "__main__":
    unittest.main()
