"""End-to-end syntax/frame/lexicon checks for Run 002 candidate SX frames."""
import json
import unittest
from pathlib import Path

from tools.noema_sx02_validate import parse, validate
from tools.noema_sx02_lexicon import LexiconValidationError

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path(__file__).parent / "fixtures"
BASELINE = json.loads((ROOT / "lexicons" / "net_ops_02.json").read_text(encoding="utf-8"))
EXPERIMENTAL = json.loads((Path(__file__).parent / "run002_experimental_lexicon.json").read_text(encoding="utf-8"))
CASE_IDS = ("A1", "A2", "B1", "B2", "C1", "C2", "D1", "D2", "E1", "E2")


def load_tree(case_id, lexicon_id=None):
    source = (FIXTURES / f"{case_id}.sx").read_text(encoding="utf-8")
    if lexicon_id is not None:
        source = source.replace("run002_experimental_01", lexicon_id)
    return parse(source)


class CandidateSXValidationTests(unittest.TestCase):
    def test_all_candidate_frames_parse_and_pass_frame_validation(self):
        for case_id in CASE_IDS:
            with self.subTest(case=case_id):
                tree = load_tree(case_id)
                result = validate(tree)
                self.assertEqual(result["profile"], "NOEMA-SX/0.2")
                self.assertEqual(result["acts"], 2 if case_id in {"C1", "C2", "D1", "D2"} else 1)

    def test_all_candidates_pass_research_only_experimental_lexicon(self):
        for case_id in CASE_IDS:
            with self.subTest(case=case_id):
                result = validate(load_tree(case_id, "run002_experimental_01"), lexicon_registry=EXPERIMENTAL)
                self.assertEqual(result["lexicon_validation"]["registry_id"], "run002_experimental_01")

    def test_current_net_ops_02_rejects_pairs_requiring_new_types(self):
        # C1/D1 are the existing profile's positive controls; other cases require
        # explicit extensions and must not be silently treated as accepted.
        for case_id in ("C1", "D1"):
            with self.subTest(case=case_id):
                validate(load_tree(case_id, "net_ops_02"), lexicon_registry=BASELINE)
        for case_id in ("A1", "A2", "B1", "B2", "C2", "D2", "E1", "E2"):
            with self.subTest(case=case_id), self.assertRaises((LexiconValidationError, ValueError)):
                validate(load_tree(case_id, "net_ops_02"), lexicon_registry=BASELINE)

    def test_scope_attachments_are_independently_preserved(self):
        b1 = load_tree("B1")
        b2 = load_tree("B2")
        def body_expr(tree):
            act = next(x for x in tree if isinstance(x, list) and x and x[0] == "acts")[1]
            body = next(x for x in act if isinstance(x, list) and x and x[0] == "body")
            return next(x for x in body[1:] if isinstance(x, list))
        def field(node, name):
            return next(x for x in node[2:] if isinstance(x, list) and x[0] == name)[1]
        for tree, event_scope, observation_scope in ((b1, "r2", "r1"), (b2, "r1", "r2")):
            obs = body_expr(tree)
            event_description = field(obs, "event")
            event_content = field(event_description, "content")
            self.assertEqual(event_description[1], "event")
            self.assertEqual(field(event_content, "scope"), event_scope)
            self.assertEqual(field(obs, "scope"), observation_scope)

    def test_d1_d2_hold_item_reference_constant_and_change_only_magnitude(self):
        def magnitude(case_id):
            tree = load_tree(case_id)
            acts = next(x for x in tree if isinstance(x, list) and x and x[0] == "acts")
            first_body = next(x for x in acts[1] if isinstance(x, list) and x and x[0] == "body")
            second_body = next(x for x in acts[2] if isinstance(x, list) and x and x[0] == "body")
            reduce_expr = next(x for x in first_body[1:] if isinstance(x, list))
            magnitude_expr = next(x for x in second_body[1:] if isinstance(x, list))
            theme = next(x for x in magnitude_expr[2:] if isinstance(x, list) and x[0] == "theme")[1]
            value = next(x for x in magnitude_expr[2:] if isinstance(x, list) and x[0] == "value")[1]
            return reduce_expr, theme, value
        d1_reduce, d1_theme, d1_value = magnitude("D1")
        d2_reduce, d2_theme, d2_value = magnitude("D2")
        self.assertEqual(d1_reduce, d2_reduce)
        self.assertEqual(d1_reduce[1], "reduce")
        self.assertEqual(next(x for x in d1_reduce[2:] if x[0] == "theme")[1], "rp_new")
        self.assertEqual(d1_theme, "#i1")
        self.assertEqual(d2_theme, "#i1")
        self.assertEqual(d1_value, "unknown")
        self.assertEqual(d2_value[1], "quantity")

    def test_e1_asserted_proposition_matches_e2_open_subject(self):
        def body(tree):
            act = next(x for x in tree if isinstance(x, list) and x and x[0] == "acts")[1]
            return next(x for x in act if isinstance(x, list) and x and x[0] == "body")[1]
        e1_proposition = body(load_tree("E1"))
        relation = body(load_tree("E2"))
        self.assertEqual(e1_proposition[0], "pred")
        self.assertEqual(relation[0], "rel")
        subject = next(x for x in relation[2:] if isinstance(x, list) and x[0] == "subject")[1]
        self.assertEqual(e1_proposition[1], "ran")
        self.assertEqual(subject[1], "ran")
        self.assertEqual(e1_proposition, subject)
        self.assertEqual(next(x for x in e1_proposition[2:] if x[0] == "experiment")[1], "e")
        self.assertEqual(next(x for x in e1_proposition[2:] if x[0] == "run")[1], "r2")

    def test_e1_asserts_while_e2_opens_the_same_proposition(self):
        def act(case_id):
            tree = load_tree(case_id)
            return next(x for x in tree if isinstance(x, list) and x and x[0] == "acts")[1]
        e1 = act("E1")
        e2 = act("E2")
        def field(node, name):
            return next(x for x in node[2:] if isinstance(x, list) and x[0] == name)[1]
        self.assertEqual(field(e1, "op"), "ASSERT")
        self.assertEqual(field(e2, "op"), "OPEN")
        e1_body = next(x for x in e1[2:] if isinstance(x, list) and x[0] == "body")
        e2_body = next(x for x in e2[2:] if isinstance(x, list) and x[0] == "body")
        self.assertEqual(next(x for x in e1_body[2:] if isinstance(x, list) and x[0] == "complete")[1], "no")
        self.assertFalse(any(isinstance(x, list) and x and x[0] == "complete" for x in e2_body[2:]))

    def test_open_truth_preserves_both_alternatives_and_no_preference(self):
        tree = load_tree("E2")
        acts = next(x for x in tree if isinstance(x, list) and x and x[0] == "acts")
        act = acts[1]
        body = next(x for x in act if isinstance(x, list) and x and x[0] == "body")
        relation = body[1]
        value = next(x for x in relation[2:] if isinstance(x, list) and x[0] == "value")
        preferred = next(x for x in relation[2:] if isinstance(x, list) and x[0] == "preferred")
        self.assertEqual(value, ["value", ["alt", "true", "false"]])
        self.assertEqual(preferred, ["preferred", "not_asserted"])

    def test_causal_source_distinguishes_event_from_observation(self):
        def agent(case_id):
            tree = load_tree(case_id)
            acts = next(x for x in tree if isinstance(x, list) and x and x[0] == "acts")
            act = acts[-1]
            body = next(x for x in act if isinstance(x, list) and x and x[0] == "body")
            relation = body[1]
            return next(x for x in relation[2:] if isinstance(x, list) and x[0] == "agent")[1]
        event_source = agent("A1")
        observation_source = agent("A2")
        self.assertEqual(event_source[0:2], ["pred", "event"])
        self.assertEqual(observation_source[0:2], ["pred", "observe"])
        observer = next(x for x in observation_source[2:] if isinstance(x, list) and x[0] == "observer")[1]
        self.assertEqual(observer[0:2], ["pred", "participant"])
        self.assertEqual(next(x for x in observer[2:] if x[0] == "id")[1], "a")
        def effect(case_id):
            tree = load_tree(case_id)
            act = next(x for x in tree if isinstance(x, list) and x and x[0] == "acts")[1]
            body = next(x for x in act if isinstance(x, list) and x and x[0] == "body")
            relation = body[1]
            return next(x for x in relation[2:] if isinstance(x, list) and x[0] == "effect")[1]
        effect_a1 = effect("A1")
        effect_a2 = effect("A2")
        self.assertEqual(effect_a1, effect_a2)
        self.assertEqual(effect_a1[0:2], ["pred", "event"])
        alarm = next(x for x in effect_a1[2:] if isinstance(x, list) and x[0] == "content")[1]
        self.assertEqual(alarm[1], "alarm")
        self.assertEqual(next(x for x in alarm[2:] if x[0] == "type")[1], "alarm_z")


if __name__ == "__main__":
    unittest.main()
