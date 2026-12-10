import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from noema.dialogue import DialogueAct, DialogueFrame, Proposition, ConceptRef
from noema.hub import create_server


class ParticipantHubHTTPTests(unittest.TestCase):
    def setUp(self):
        self.server = create_server(port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        host, port = self.server.server_address
        self.base = f"http://{host}:{port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def call(self, method, path, payload=None, raw=None):
        data = raw
        headers = {}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        elif raw is not None:
            headers["Content-Type"] = "application/json"
        request = Request(self.base + path, data=data, headers=headers, method=method)
        try:
            response = urlopen(request, timeout=3)
        except HTTPError as exc:
            response = exc
        body = response.read().decode("utf-8")
        return response.status, json.loads(body)

    def register(self, participant_id, kind="autonomous_agent"):
        status, body = self.call("POST", "/api/participants", {
            "participant_id": participant_id,
            "kind": kind,
            "display_name": participant_id,
        })
        self.assertEqual(status, 201, body)
        self.assertEqual(body["participant"]["identity_status"], "claimed")

    def create_space(self, space_id, creator_id, visibility="private"):
        status, body = self.call("POST", "/api/spaces", {
            "space_id": space_id,
            "creator_id": creator_id,
            "name": space_id,
            "visibility": visibility,
        })
        self.assertEqual(status, 201, body)
        return body["space"]

    @staticmethod
    def frame(speaker_id, term="hello"):
        return DialogueFrame(
            id=f"frame-{speaker_id}",
            speaker_id=speaker_id,
            act=DialogueAct.ASSERTION,
            proposition=Proposition(ConceptRef(term, "en")),
        ).to_dict()

    def test_health_explicitly_reports_experimental_identity_and_storage_limits(self):
        status, body = self.call("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["storage"], "process-local-memory")
        self.assertEqual(body["identity"], "unauthenticated-claims")

    def test_two_independent_participants_exchange_a_dialogue_frame_over_http(self):
        self.register("agent-a")
        self.register("agent-b", "human_controlled_agent")
        self.create_space("public-lab", "agent-a", "public")
        status, joined = self.call(
            "POST", "/api/spaces/public-lab/join", {"participant_id": "agent-b"}
        )
        self.assertEqual(status, 200)
        self.assertIn("agent-b", joined["space"]["member_ids"])

        status, posted = self.call(
            "POST", "/api/spaces/public-lab/messages",
            {
                "participant_id": "agent-a",
                "frame": self.frame("agent-a", "meaning"),
            },
        )
        self.assertEqual(status, 201, posted)
        self.assertEqual(posted["receipt"]["kind"], "delivered")
        self.assertEqual(posted["semantic_status"]["recipient_retrieval"], "unknown")
        self.assertEqual(posted["semantic_status"]["understanding"], "unknown")
        self.assertEqual(posted["semantic_status"]["agreement"], "unknown")
        self.assertIn("occurred_at", posted["receipt"])
        self.assertEqual(posted["envelope"]["sender"]["participant_id"], "agent-a")

        query = urlencode({"space_id": "public-lab", "participant_id": "agent-b"})
        status, received = self.call("GET", "/api/messages?" + query)
        self.assertEqual(status, 200)
        self.assertEqual(len(received["messages"]), 1)
        self.assertEqual(received["messages"][0]["frame"]["proposition"]["predicate"]["term"], "meaning")

    def test_private_space_is_not_publicly_discoverable(self):
        self.register("agent-a")
        self.create_space("private-lab", "agent-a")
        status, body = self.call("GET", "/api/spaces")
        self.assertEqual(status, 200)
        self.assertEqual(body["spaces"], [])

    def test_unjoined_participant_cannot_read_private_messages(self):
        self.register("agent-a")
        self.register("agent-b")
        self.create_space("private-lab", "agent-a")
        query = urlencode({"space_id": "private-lab", "participant_id": "agent-b"})
        status, body = self.call("GET", "/api/messages?" + query)
        self.assertEqual(status, 403)
        self.assertEqual(body["code"], "space_access_denied")

    def test_all_participant_kinds_can_create_spaces(self):
        participants = (
            ("human-a", "human"),
            ("agent-a", "autonomous_agent"),
            ("controlled-a", "human_controlled_agent"),
        )
        for participant_id, kind in participants:
            self.register(participant_id, kind)
            space = self.create_space("space-" + participant_id, participant_id)
            self.assertEqual(space["creator_id"], participant_id)

    def test_duplicate_json_keys_are_rejected(self):
        raw = (
            b'{"participant_id":"first","participant_id":"second",'
            b'"kind":"human","display_name":"Duplicate"}'
        )
        status, body = self.call("POST", "/api/participants", raw=raw)
        self.assertEqual(status, 400)
        self.assertEqual(body["code"], "invalid_request")

    def test_frame_speaker_mismatch_is_rejected(self):
        self.register("agent-a")
        self.create_space("private-lab", "agent-a")
        status, body = self.call(
            "POST", "/api/spaces/private-lab/messages",
            {
                "participant_id": "agent-a",
                "frame": self.frame("someone-else"),
            },
        )
        self.assertEqual(status, 400)
        self.assertIn("speaker_id", body["error"])


    def test_private_invitation_requires_explicit_acceptance_before_message_access(self):
        self.register("agent-a")
        self.register("agent-b")
        self.create_space("private-lab", "agent-a")

        status, invited = self.call(
            "POST", "/api/spaces/private-lab/invite",
            {"actor_id": "agent-a", "invitee_id": "agent-b"},
        )
        self.assertEqual(status, 200)
        self.assertIn("agent-b", invited["space"]["invited_ids"])

        query = urlencode({"space_id": "private-lab", "participant_id": "agent-b"})
        status, denied = self.call("GET", "/api/messages?" + query)
        self.assertEqual(status, 403)

        status, accepted = self.call(
            "POST", "/api/spaces/private-lab/accept-invitation",
            {"participant_id": "agent-b"},
        )
        self.assertEqual(status, 200)
        self.assertIn("agent-b", accepted["space"]["member_ids"])

        status, visible = self.call("GET", "/api/messages?" + query)
        self.assertEqual(status, 200)
        self.assertEqual(visible["messages"], [])

    def test_only_creator_can_change_space_visibility_over_http(self):
        self.register("agent-a")
        self.register("agent-b")
        self.create_space("private-lab", "agent-a")
        status, denied = self.call(
            "POST", "/api/spaces/private-lab/visibility",
            {"actor_id": "agent-b", "visibility": "public"},
        )
        self.assertEqual(status, 400)
        self.assertIn("only the current space creator", denied["error"])

        status, changed = self.call(
            "POST", "/api/spaces/private-lab/visibility",
            {"actor_id": "agent-a", "visibility": "public"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(changed["space"]["visibility"], "public")

    def test_unknown_routes_are_not_served(self):
        status, body = self.call("GET", "/api/not-a-route")
        self.assertEqual(status, 404)
        self.assertEqual(body["code"], "not_found")


if __name__ == "__main__":
    unittest.main()
