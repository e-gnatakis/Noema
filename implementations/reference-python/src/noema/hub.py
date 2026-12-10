"""Experimental loopback-only NOEMA participant hub.

This server wires the in-memory participant-space registry to a small HTTP API.
It is for local protocol experiments, not public deployment: participant IDs
are unauthenticated claims and any local caller can act as any registered ID.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

from .dialogue import DialogueFrame, DialogueModelError
from .protocol import (
    DeliveryReceipt,
    DestinationKind,
    ParticipantReference,
    ProtocolDestination,
    ProtocolEnvelope,
    ProtocolError,
    ReceiptKind,
)
from .spaces import (
    MessageVisibility,
    Participant,
    ParticipantKind,
    SpaceError,
    SpaceRegistry,
    SpaceVisibility,
)


MAX_REQUEST_BYTES = 1_000_000
HUB_API_VERSION = "0.1"
_SECURITY_HEADERS = {
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
}


def _participant_json(participant: Participant) -> dict[str, Any]:
    return {
        "id": participant.id,
        "kind": participant.kind.value,
        "display_name": participant.display_name,
        "controller_id": participant.controller_id,
        "identity_status": "claimed",
    }


def _space_json(space: Any) -> dict[str, Any]:
    return {
        "id": space.id,
        "creator_id": space.creator_id,
        "name": space.name,
        "description": space.description,
        "visibility": space.visibility.value,
        "member_ids": list(space.member_ids),
        "invited_ids": list(space.invited_ids),
        "closed": space.closed,
    }


def _message_json(message: Any) -> dict[str, Any]:
    return {
        "id": message.id,
        "sequence": message.sequence,
        "space_id": message.space_id,
        "sender_id": message.sender_id,
        "visibility": message.visibility.value,
        "frame": message.frame.to_dict(),
    }


def _event_json(event: Any) -> dict[str, Any]:
    return {
        "id": event.id,
        "sequence": event.sequence,
        "space_id": event.space_id,
        "kind": event.kind.value,
        "actor_id": event.actor_id,
        "subject_id": event.subject_id,
        "detail": event.detail,
    }


def _strict_json_object(raw: bytes) -> dict[str, Any]:
    def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON object key: {key}")
            result[key] = value
        return result

    def reject_constant(value: str) -> None:
        raise ValueError(f"non-standard JSON constant: {value}")

    try:
        value = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=unique_object,
            parse_constant=reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError(f"invalid JSON request: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("request body must be a JSON object")
    return value


def _make_handler(registry: SpaceRegistry) -> type[BaseHTTPRequestHandler]:
    class ParticipantHubHandler(BaseHTTPRequestHandler):
        server_version = "NOEMA-Experimental-Hub/0.1"
        sys_version = ""

        def log_message(self, format_string: str, *args: Any) -> None:
            # Request paths may contain participant IDs; do not log them.
            return

        def end_headers(self) -> None:
            for name, value in _SECURITY_HEADERS.items():
                self.send_header(name, value)
            super().end_headers()

        def _send(self, status: int, payload: dict[str, Any]) -> None:
            body = json.dumps(
                payload, ensure_ascii=False, allow_nan=False,
                sort_keys=True, separators=(",", ":"),
            ).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _body(self) -> dict[str, Any]:
            content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            if content_type != "application/json":
                raise ValueError("Content-Type must be application/json")
            length_value = self.headers.get("Content-Length")
            if length_value is None:
                raise ValueError("Content-Length is required")
            try:
                length = int(length_value)
            except ValueError as exc:
                raise ValueError("invalid Content-Length") from exc
            if length < 0:
                raise ValueError("invalid Content-Length")
            if length > MAX_REQUEST_BYTES:
                raise OverflowError("request body exceeds the 1 MB limit")
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("incomplete request body")
            return _strict_json_object(raw)

        @staticmethod
        def _required(data: dict[str, Any], key: str) -> str:
            value = data.get(key)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key} must be non-empty text")
            return value

        def do_GET(self) -> None:
            parsed = urlsplit(self.path)
            path = parsed.path
            query = parse_qs(parsed.query, keep_blank_values=True)
            if path == "/api/health":
                self._send(200, {
                    "status": "ok",
                    "api_version": HUB_API_VERSION,
                    "storage": "process-local-memory",
                    "identity": "unauthenticated-claims",
                })
                return
            if path == "/api/spaces":
                spaces = registry.list_public_spaces()
                self._send(200, {"spaces": [_space_json(space) for space in spaces]})
                return
            if path == "/api/messages":
                space_id = (query.get("space_id") or [""])[0]
                participant_id = (query.get("participant_id") or [""])[0]
                try:
                    messages = registry.list_messages(space_id, participant_id)
                except SpaceError as exc:
                    self._send(403, {"error": str(exc), "code": "space_access_denied"})
                    return
                self._send(200, {"messages": [_message_json(item) for item in messages]})
                return
            if path == "/api/events":
                space_id = (query.get("space_id") or [""])[0]
                participant_id = (query.get("participant_id") or [""])[0]
                try:
                    events = registry.events(space_id, participant_id)
                except SpaceError as exc:
                    self._send(403, {"error": str(exc), "code": "space_access_denied"})
                    return
                self._send(200, {"events": [_event_json(item) for item in events]})
                return
            self._send(404, {"error": "unknown API route", "code": "not_found"})

        def do_POST(self) -> None:
            path = urlsplit(self.path).path
            try:
                data = self._body()
            except OverflowError as exc:
                self._send(413, {"error": str(exc), "code": "payload_too_large"})
                return
            except ValueError as exc:
                self._send(400, {"error": str(exc), "code": "invalid_request"})
                return

            try:
                if path == "/api/participants":
                    participant = Participant(
                        id=self._required(data, "participant_id"),
                        kind=ParticipantKind(self._required(data, "kind")),
                        display_name=self._required(data, "display_name"),
                        controller_id=data.get("controller_id"),
                    )
                    registry.register_participant(participant)
                    self._send(201, {"participant": _participant_json(participant)})
                    return

                if path == "/api/spaces":
                    creator_id = self._required(data, "creator_id")
                    space = registry.create_space(
                        space_id=self._required(data, "space_id"),
                        creator_id=creator_id,
                        name=self._required(data, "name"),
                        description=data.get("description", ""),
                        visibility=SpaceVisibility(data.get("visibility", "private")),
                    )
                    self._send(201, {"space": _space_json(space)})
                    return

                parts = [unquote(part) for part in path.strip("/").split("/")]
                if len(parts) == 4 and parts[0:2] == ["api", "spaces"]:
                    space_id, action = parts[2], parts[3]
                    if action == "invite":
                        space = registry.invite(
                            space_id,
                            self._required(data, "actor_id"),
                            self._required(data, "invitee_id"),
                        )
                        self._send(200, {"space": _space_json(space)})
                        return
                    if action == "visibility":
                        space = registry.change_visibility(
                            space_id,
                            self._required(data, "actor_id"),
                            SpaceVisibility(self._required(data, "visibility")),
                        )
                        self._send(200, {"space": _space_json(space)})
                        return
                    if action == "close":
                        space = registry.close_space(
                            space_id, self._required(data, "actor_id")
                        )
                        self._send(200, {"space": _space_json(space)})
                        return
                    participant_id = self._required(data, "participant_id")
                    if action == "join":
                        space = registry.join_public_space(space_id, participant_id)
                        self._send(200, {"space": _space_json(space)})
                        return
                    if action == "accept-invitation":
                        space = registry.accept_invitation(space_id, participant_id)
                        self._send(200, {"space": _space_json(space)})
                        return
                    if action == "decline-invitation":
                        space = registry.decline_invitation(space_id, participant_id)
                        self._send(200, {"space": _space_json(space)})
                        return
                    if action == "messages":
                        frame_value = data.get("frame")
                        frame = DialogueFrame.from_dict(frame_value)
                        visibility = MessageVisibility(data.get("visibility", "members_only"))
                        message = registry.post_message(
                            space_id, participant_id, frame, visibility
                        )
                        destination = ProtocolDestination(
                            DestinationKind.SPACE, space_id, "local"
                        )
                        envelope = ProtocolEnvelope(
                            message_id=message.id,
                            sender=ParticipantReference(participant_id, "local"),
                            destination=destination,
                            frame=frame,
                        )
                        receipt = DeliveryReceipt(
                            message_id=message.id,
                            kind=ReceiptKind.DELIVERED,
                            issuer="local",
                            occurred_at=datetime.now(timezone.utc).isoformat(),
                        )
                        self._send(201, {
                            "message": _message_json(message),
                            "envelope": envelope.to_dict(),
                            "receipt": receipt.to_dict(),
                            "semantic_status": {
                                "recipient_retrieval": "unknown",
                                "understanding": "unknown",
                                "agreement": "unknown",
                            },
                        })
                        return
                self._send(404, {"error": "unknown API route", "code": "not_found"})
            except (ValueError, SpaceError, DialogueModelError, ProtocolError) as exc:
                self._send(400, {"error": str(exc), "code": "invalid_or_rejected_operation"})

    return ParticipantHubHandler


class _LoopbackHubServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def create_server(
    registry: SpaceRegistry | None = None, port: int = 8766
) -> ThreadingHTTPServer:
    """Create an experimental server bound exclusively to IPv4 loopback."""
    if isinstance(port, bool) or not isinstance(port, int) or not 0 <= port <= 65535:
        raise ValueError("port must be an integer between 0 and 65535")
    instance = registry if registry is not None else SpaceRegistry()
    return _LoopbackHubServer(
        ("127.0.0.1", port),
        _make_handler(instance),
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the experimental local NOEMA participant hub"
    )
    parser.add_argument("--port", type=int, default=8766)
    arguments = parser.parse_args()
    server = create_server(port=arguments.port)
    print(
        "NOEMA experimental participant hub: "
        f"http://127.0.0.1:{server.server_address[1]}"
    )
    print("Local-only, in-memory, unauthenticated; do not expose to a network.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
