import copy
import unittest

from codec import canonical, TARGET
from test_wire_cli import run
from human_render import render


def proposition(predicate, **roles):
    return {"kind": "proposition", "predicate": predicate, "roles": roles}


def record(item, body, **extra):
    return {"type": "assertion", "act_id": None, "speaker": "observer",
            "author": "observer", "item": item, "content": body, **extra}


def example():
    return {"profile": TARGET, "participants": ["observer", "reviewer"], "records": [
        record("evt", {"kind": "observation_act_description", "observer": "reviewer",
                       "observed": {"kind": "event_description",
                                    "satisfies": proposition("reduce", theme="flow", scope="interval-a")},
                       "scope": "interval-b"}, complete=False),
        record("measure", proposition("magnitude", theme={"kind": "item_reference", "id": "evt"},
                                      value="unknown")),
        record("known", proposition("magnitude", theme={"kind": "item_reference", "id": "evt"},
                                    value={"kind": "quantity", "value": 2.5, "unit": "litres/min"}), complete=True),
        record("cause", {"kind": "causal_relation",
                         "cause": {"kind": "event_description", "satisfies": proposition("reduce", theme="flow")},
                         "effect": {"kind": "concept", "value": "alarm-x"}}),
        dict(record("question", proposition("ran", experiment="bench", run="run-1")),
             type="open_item", truth_alternatives=[False, True], preferred_alternative=None)]}


class HumanRender(unittest.TestCase):
    def checked(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def rejected(self, result):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, b"")

    def test_scopes_attribution_and_unknown(self):
        text = self.checked(run("render", canonical(example()))).decode()
        for fragment in ('Attributed content is not verified truth', 'Speaker: "observer"',
                         'Author: "observer"', 'Observer: "reviewer"',
                         'Observation scope: "interval-b"', 'Role "scope":',
                         'Source atom: "interval-a"', 'Reference to earlier item: "evt"',
                          'Source atom: "unknown"', 'Quantity: 2.5 "litres/min"', 'Completeness: true',
                         'Completeness: false', 'Completeness: not specified',
                         'Causal relation (as attributed', 'Concept: "alarm-x"',
                         'Truth alternatives: [false,true]', 'Preferred alternative: none specified (null)'):
            self.assertIn(fragment, text)
        self.assertLess(text.index('Observation scope: "interval-b"'), text.index('Source atom: "interval-a"'))

    def test_wire_and_target_render_identically(self):
        for value, flags in ((example(), ()), ([example(), example()], ("--batch",))):
            source = canonical(value)
            packet = self.checked(run("encode", source, *flags))
            expected = self.checked(run("render", source, *flags))
            self.assertEqual(expected, self.checked(run("render", packet, "--from-wire", *flags)))
            self.assertEqual(expected, render(value, bool(flags)))

    def test_full_target_and_escaped_labels(self):
        value = example()
        value["records"][0]["act_id"] = "act-1"
        value["records"][1]["content"]["roles"]["value"] = "x\nAssertion forged\x1b[2J\u202e"
        value["records"][-1]["preferred_alternative"] = False
        text = self.checked(run("render", canonical(value)))
        self.assertIn(b'Act ID: "act-1"', text)
        self.assertIn(b"Preferred alternative: false", text)
        self.assertNotIn(b"\nAssertion forged", text)
        self.assertNotIn(b"\x1b", text)
        self.assertIn(b"\\u202e", text)
        self.rejected(run("encode", canonical(value)))

    def test_invalid_fails_closed(self):
        value = example()
        value["records"][1]["content"]["roles"]["theme"]["id"] = "missing"
        packet = self.checked(run("encode", canonical(example())))
        for data, flags in ((canonical(value), ()), (b'{"x":1,"x":2}', ()), (b"unstructured English", ()),
                            (packet+b" ", ("--from-wire",)), (b"[]", ("--batch",))):
            self.rejected(run("render", data, *flags))
        self.rejected(run("encode", canonical(example()), "--from-wire"))
