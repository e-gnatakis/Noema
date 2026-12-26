"""Runbook consistency checks, not a dispatcher or a new gate."""
import importlib.util
import inspect
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REGISTRY = json.loads((HERE / "routes.json").read_text(encoding="utf-8"))
EXPECTED = {
    "reported_source_literals": ("experiments/source-literal-guard-01/literal_guard.py",
        "check_typed", "literal_status", {"MATCH": 0, "REFUSE": 2, "NOT_RUN": 2}),
    "lost_required_premise": ("experiments/premise-revalidation-01/premise_revalidation.py",
        "check_transition", "transition_status", {"REVALIDATED_REPORTED": 0, "OPEN": 3, "REFUSE": 2}),
    "local_artifact_bytes": ("experiments/local-artifact-sidecar-01/local_artifact_sidecar.py",
        "check_artifacts", "status", {"MATCH": None, "REFUSE": None}),
}


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class RunbookTests(unittest.TestCase):
    def test_explicit_closed_route_index(self):
        self.assertEqual(set(REGISTRY), {"profile", "selection", "no_route", "trust_boundary", "routes"})
        self.assertEqual(REGISTRY["profile"], "NOEMA-AGENT-GATE-SELECTION/0.1")
        self.assertEqual(REGISTRY["selection"], "explicit_caller_choice_only")
        routes = REGISTRY["routes"]
        self.assertEqual(len(routes), len(EXPECTED))
        self.assertEqual({r["task_kind"] for r in routes}, set(EXPECTED))
        for r in routes:
            self.assertEqual(set(r), {"task_kind", "eligibility", "do_not_route_if", "frozen_inputs",
                                      "api", "cli", "result", "malformed"})
            self.assertTrue(all(r[k] for k in ("eligibility", "do_not_route_if", "frozen_inputs", "malformed")))
            self.assertEqual(set(r["api"]), {"file", "function", "parameters"})
            self.assertEqual(set(r["result"]), {"format", "status_field", "statuses",
                                               "additional_fields", "false_fields"})

    def test_existing_api_signatures_and_receipt_fields(self):
        for r in REGISTRY["routes"]:
            kind = r["task_kind"]
            with self.subTest(kind=kind):
                path, function, status_field, exits = EXPECTED[kind]
                self.assertEqual(r["api"]["file"], path)
                self.assertEqual(r["api"]["function"], function)
                module = load_module(path, "_runbook_" + kind)
                signature = inspect.signature(getattr(module, function))
                self.assertEqual(list(signature.parameters), r["api"]["parameters"])
                result = r["result"]
                self.assertEqual(result["format"], module.RESULT)
                self.assertEqual(result["status_field"], status_field)
                self.assertEqual({k: v["exit"] for k, v in result["statuses"].items()}, exits)
                if kind == "local_artifact_bytes":
                    self.assertIsNone(r["cli"])
                    self.assertFalse(hasattr(module, "main"))
                else:
                    self.assertEqual(r["cli"]["file"], path)
                    self.assertTrue(callable(module.main))
                # Check the underlying receipt constructors, not simulated gate success.
                # Actual validation and CLI exit behavior are separately tested by
                # the existing three gate suites run in this workflow.
                for status in exits:
                    if kind == "reported_source_literals":
                        receipt = module.result({}, status, [])
                    elif kind == "lost_required_premise":
                        receipt = module.answer(status, [], recorded_state="NOT_RUN" if status == "OPEN" else None)
                    else:
                        receipt = module.answer(status, [], 0)
                    self.assertEqual(receipt["format"], result["format"])
                    self.assertEqual(receipt[status_field], status)
                    self.assertEqual(set(receipt), {"format", status_field} |
                                     set(result["additional_fields"]) | set(result["false_fields"]))
                    for key in result["false_fields"]:
                        self.assertIs(receipt[key], False)

if __name__ == "__main__":
    unittest.main()
