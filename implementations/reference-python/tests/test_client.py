import threading
import unittest

from noema import (
    DialogueAct,
    DialogueFrame,
    HubClient,
    HubClientError,
    ParticipantKind,
    Proposition,
    ConceptRef,
    SpaceVisibility,
)
from noema.hub import create_server


class HubClientTests(unittest.TestCase):
    def setUp(self):
        self.server = create_server(port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        host, port = self.server.server_address
        self.client = HubClient(f"http://{host}:{port}")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def test_client_registers_participants_creates_space_and_exchanges_frame(self):
        health = self.client.health()
        self.assertEqual(health["status"], "ok")

        self.client.register_participant(
            "agent-a", ParticipantKind.AUTONOMOUS_AGENT, "Agent A"
        )
        self.client.register_participant(
            "agent-b", ParticipantKind.HUMAN_CONTROLLED_AGENT, "Agent B"
        )
        self.client.create_space(
            "client-lab", "agent-a", "Client Lab",
            visibility=SpaceVisibility.PUBLIC,
        )
        self.client.join_public_space("client-lab", "agent-b")

        frame = DialogueFrame(
            id="client-frame-1",
            speaker_id="agent-a",
            act=DialogueAct.ASSERTION,
            proposition=Proposition(ConceptRef("cooperation", "en")),
        )
        posted = self.client.post_message("client-lab", "agent-a", frame)
        self.assertEqual(posted["receipt"]["kind"], "delivered")

        received = self.client.list_messages("client-lab", "agent-b")
        self.assertEqual(len(received["messages"]), 1)
        self.assertEqual(
            received["messages"][0]["frame"]["proposition"]["predicate"]["term"],
            "cooperation",
        )
        events = self.client.list_events("client-lab", "agent-a")
        self.assertGreaterEqual(len(events["events"]), 3)

    def test_client_invitation_workflow(self):
        self.client.register_participant("human-a", ParticipantKind.HUMAN, "Human A")
        self.client.register_participant("agent-a", ParticipantKind.AUTONOMOUS_AGENT, "Agent A")
        self.client.create_space("private-lab", "human-a", "Private Lab")
        self.client.invite("private-lab", "human-a", "agent-a")
        accepted = self.client.accept_invitation("private-lab", "agent-a")
        self.assertIn("agent-a", accepted["space"]["member_ids"])

    def test_client_surfaces_http_error_code_and_status(self):
        self.client.register_participant("agent-a", ParticipantKind.AUTONOMOUS_AGENT, "Agent A")
        with self.assertRaises(HubClientError) as caught:
            self.client.register_participant(
                "agent-a", ParticipantKind.AUTONOMOUS_AGENT, "Duplicate"
            )
        self.assertEqual(caught.exception.status, 400)
        self.assertEqual(caught.exception.code, "invalid_or_rejected_operation")

    def test_client_refuses_non_loopback_base_urls(self):
        for value in (
            "https://127.0.0.1:8766",
            "http://localhost:8766",
            "http://192.0.2.1:8766",
            "http://user@127.0.0.1:8766",
            "http://127.0.0.1",
        ):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    HubClient(value)

    def test_client_refuses_non_dialogue_frame_messages(self):
        with self.assertRaises(TypeError):
            self.client.post_message("space", "agent", {"not": "a frame"})


if __name__ == "__main__":
    unittest.main()
