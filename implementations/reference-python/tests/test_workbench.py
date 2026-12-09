import json
from http.client import HTTPConnection
from pathlib import Path
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from noema.dialogue import (
    Attribution, AttributionMode, Condition, ConditionOperator, ConceptRef,
    DialogueAct, DialogueFrame, EpistemicStatus, Proposition, Reference,
    ReferenceStatus, SemanticArgument, SenseReference, Uncertainty,
    UncertaintyDimension,
)
from noema.workbench import create_server, inspect_frame


def make_sense(sense_id="sense-a", revision="a" * 64):
    return SenseReference("lex-a", revision, "entry-a", sense_id)


def make_proposition(term="φως", candidates=()):
    return Proposition(
        ConceptRef(term, "el", tuple(candidates)),
        (SemanticArgument("theme", "light"),),
    )


def make_frame(**overrides):
    values = {
        "id": "frame-1",
        "speaker_id": "participant-a",
        "act": DialogueAct.ASSERTION,
        "proposition": make_proposition(candidates=(make_sense(),)),
    }
    values.update(overrides)
    return DialogueFrame(**values)


class WorkbenchInspectionTests(unittest.TestCase):
    def test_proposition_summary_exposes_semantic_distinctions(self):
        frame = make_frame(
            act=DialogueAct.QUESTION,
            attribution=Attribution("participant-source", AttributionMode.REPORTED),
            epistemic_status=EpistemicStatus.REPORTED,
            references=(Reference("r1", ReferenceStatus.UNRESOLVED, label="that idea"),),
            uncertainties=(Uncertainty(
                UncertaintyDimension.MEANING, "Two readings remain possible."
            ),),
        )
        summary = inspect_frame(frame)
        self.assertEqual(summary["act"], "question")
        self.assertEqual(summary["speaker_id"], "participant-a")
        self.assertEqual(summary["attribution"]["source_participant_id"], "participant-source")
        self.assertEqual(summary["content"]["kind"], "proposition")
        self.assertEqual(summary["content"]["predicate"]["term"], "φως")
        self.assertEqual(len(summary["content"]["predicate"]["candidate_senses"]), 1)
        self.assertEqual(summary["references"][0]["status"], "unresolved")
        self.assertEqual(summary["uncertainties"][0]["dimension"], "meaning")

    def test_conditional_summary_preserves_operator_and_left_right(self):
        frame = make_frame(
            proposition=None,
            condition=Condition(
                ConditionOperator.ONLY_IF,
                make_proposition("act"),
                make_proposition("permission"),
            ),
        )
        summary = inspect_frame(frame)
        self.assertEqual(summary["content"]["kind"], "condition")
        self.assertEqual(summary["content"]["operator"], "only_if")
        self.assertEqual(summary["content"]["left"]["predicate"]["term"], "act")
        self.assertEqual(summary["content"]["right"]["predicate"]["term"], "permission")

    def test_summary_does_not_invent_source_text_or_private_reasoning(self):
        summary = inspect_frame(make_frame())
        encoded = json.dumps(summary)
        self.assertNotIn("source_text", encoded)
        self.assertNotIn("private_reasoning", encoded)
        self.assertNotIn("chain_of_thought", encoded)


class WorkbenchAssetTests(unittest.TestCase):
    def setUp(self):
        self.assets = Path(__file__).parents[1] / "src" / "noema" / "workbench_static"

    def test_workbench_static_assets_exist(self):
        for name in ("index.html", "app.js", "styles.css"):
            with self.subTest(asset=name):
                self.assertTrue((self.assets / name).is_file())

    def test_source_text_is_not_read_or_sent_by_client_script(self):
        script = (self.assets / "app.js").read_text(encoding="utf-8")
        inspect_start = script.index("async function inspectFrame()")
        inspect_end = script.index("async function copyCanonicalFrame()")
        inspect_code = script[inspect_start:inspect_end]
        self.assertIn('const frameJson = frameEditor.value', inspect_code)
        self.assertIn("body: frameJson", inspect_code)
        self.assertNotIn('getElementById("source-text")', inspect_code)
        self.assertNotIn("sourceText", inspect_code)

    def test_client_uses_no_browser_storage_or_html_injection(self):
        script = (self.assets / "app.js").read_text(encoding="utf-8")
        for forbidden in ("localStorage", "sessionStorage", "document.cookie",
                          "innerHTML", "insertAdjacentHTML", "eval("):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, script)


    def test_ai_translation_prompt_requires_an_explicit_copy_control(self):
        page = (self.assets / "index.html").read_text(encoding="utf-8")
        script = (self.assets / "app.js").read_text(encoding="utf-8")
        self.assertIn('id="copy-translation-prompt"', page)
        self.assertIn("Nothing is sent automatically", page)
        self.assertIn("Paste it only into an AI service you trust", page)
        self.assertIn("async function copyTranslationPrompt()", script)

    def test_source_text_is_used_only_by_explicit_prompt_copy_not_inspection(self):
        script = (self.assets / "app.js").read_text(encoding="utf-8")
        inspect_start = script.index("async function inspectFrame()")
        inspect_end = script.index("async function copyCanonicalFrame()")
        inspect_code = script[inspect_start:inspect_end]
        prompt_start = script.index("async function copyTranslationPrompt()")
        prompt_end = script.index("async function inspectFrame()")
        prompt_code = script[prompt_start:prompt_end]
        self.assertNotIn('getElementById("source-text")', inspect_code)
        self.assertIn('getElementById("source-text")', prompt_code)
        self.assertIn("navigator.clipboard.writeText(prompt)", prompt_code)
        self.assertNotIn("fetch(", prompt_code)
        self.assertIn("JSON.stringify(sourceText)", prompt_code)

    def test_workbench_has_no_external_asset_or_api_dependencies(self):
        for name in ("index.html", "app.js", "styles.css"):
            content = (self.assets / name).read_text(encoding="utf-8")
            with self.subTest(asset=name):
                self.assertNotIn("https://", content)
                self.assertNotIn("http://", content)


class WorkbenchHTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(port=0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, path, data=None, headers=None):
        request = Request(
            self.base_url + path,
            data=data,
            headers=headers or {},
            method="POST" if data is not None else "GET",
        )
        return urlopen(request, timeout=3)

    def test_server_binds_only_to_loopback(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_health_endpoint_reports_schema_version(self):
        with self.request("/api/health") as response:
            payload = json.loads(response.read())
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["schema_version"], "0.1")

    def test_static_workbench_page_is_served(self):
        with self.request("/") as response:
            page = response.read().decode("utf-8")
        self.assertIn("source-text", page)
        self.assertIn("frame-json", page)

    def test_inspect_endpoint_returns_canonical_frame_and_summary(self):
        frame = make_frame()
        body = frame.to_json().encode("utf-8")
        with self.request(
            "/api/inspect",
            data=body,
            headers={"Content-Type": "application/json"},
        ) as response:
            payload = json.loads(response.read())
        self.assertEqual(payload["canonical_json"], frame.to_json())
        self.assertEqual(payload["summary"]["act"], "assertion")

    def test_invalid_frame_returns_bounded_client_error(self):
        with self.assertRaises(HTTPError) as caught:
            self.request(
                "/api/inspect",
                data=b'{"schema_version":"0.1","source_text":"private"}',
                headers={"Content-Type": "application/json"},
            )
        self.assertEqual(caught.exception.code, 400)
        payload = json.loads(caught.exception.read())
        self.assertIn("error", payload)

    def test_oversized_request_is_rejected_before_body_read(self):
        connection = HTTPConnection(
            "127.0.0.1", self.server.server_address[1], timeout=3
        )
        connection.putrequest("POST", "/api/inspect")
        connection.putheader("Content-Type", "application/json")
        connection.putheader("Content-Length", "1000001")
        connection.endheaders()
        response = connection.getresponse()
        self.assertEqual(response.status, 413)
        self.assertIn("1 MB", json.loads(response.read())["error"])
        connection.close()

    def test_unknown_api_route_is_not_exposed(self):
        with self.assertRaises(HTTPError) as caught:
            self.request("/api/private-state")
        self.assertEqual(caught.exception.code, 404)

    def test_responses_disable_caching_and_sniffing(self):
        with self.request("/api/health") as response:
            self.assertIn("no-store", response.headers.get("Cache-Control", ""))
            self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
            self.assertIn("default-src 'self'", response.headers.get("Content-Security-Policy", ""))


if __name__ == "__main__":
    unittest.main()
