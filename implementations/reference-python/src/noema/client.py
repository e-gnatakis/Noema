"""Dependency-free client for the experimental loopback NOEMA participant hub.

The client deliberately targets the local hub only. It does not authenticate
participant IDs; it is a convenience adapter for local agent experiments.
"""
from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from typing import Any

from .dialogue import DialogueFrame
from .spaces import ParticipantKind, SpaceVisibility, MessageVisibility


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        return None


class HubClientError(RuntimeError):
    """HTTP or protocol error returned by the local experimental hub."""

    def __init__(self, message: str, *, status: int | None = None, code: str | None = None):
        super().__init__(message)
        self.status = status
        self.code = code


class HubClient:
    """Small synchronous client for a hub bound to 127.0.0.1."""

    def __init__(self, base_url: str = "http://127.0.0.1:8766", timeout: float = 5.0):
        if not isinstance(base_url, str):
            raise ValueError("base_url must be text")
        parsed = urlsplit(base_url)
        if (
            parsed.scheme != "http"
            or parsed.hostname != "127.0.0.1"
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in ("", "/")
            or parsed.query
            or parsed.fragment
            or parsed.port is None
        ):
            raise ValueError("base_url must be an http URL on 127.0.0.1 with an explicit port")
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ValueError("timeout must be a positive number")
        self.base_url = f"http://127.0.0.1:{parsed.port}"
        self.timeout = float(timeout)

    def _request(
        self, method: str, path: str, payload: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        data = None
        headers = {"Accept": "application/json"}
        if payload is not None:
            data = json.dumps(
                payload, ensure_ascii=False, allow_nan=False,
                sort_keys=True, separators=(",", ":"),
            ).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = Request(self.base_url + path, data=data, headers=headers, method=method)
        try:
            opener = build_opener(ProxyHandler({}), _NoRedirect())
            with opener.open(request, timeout=self.timeout) as response:
                raw = response.read()
        except HTTPError as exc:
            raw = exc.read()
            try:
                error = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                error = {}
            raise HubClientError(
                error.get("error", f"hub returned HTTP {exc.code}"),
                status=exc.code,
                code=error.get("code"),
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise HubClientError(f"could not reach local NOEMA hub: {exc}") from exc
        try:
            result = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise HubClientError("hub returned invalid JSON") from exc
        if not isinstance(result, dict):
            raise HubClientError("hub response must be a JSON object")
        return result

    def health(self) -> dict[str, Any]:
        return self._request("GET", "/api/health")

    def register_participant(
        self,
        participant_id: str,
        kind: ParticipantKind | str,
        display_name: str,
        controller_id: str | None = None,
    ) -> dict[str, Any]:
        return self._request("POST", "/api/participants", {
            "participant_id": participant_id,
            "kind": kind.value if isinstance(kind, ParticipantKind) else kind,
            "display_name": display_name,
            "controller_id": controller_id,
        })

    def create_space(
        self,
        space_id: str,
        creator_id: str,
        name: str,
        description: str = "",
        visibility: SpaceVisibility | str = SpaceVisibility.PRIVATE,
    ) -> dict[str, Any]:
        return self._request("POST", "/api/spaces", {
            "space_id": space_id,
            "creator_id": creator_id,
            "name": name,
            "description": description,
            "visibility": visibility.value if isinstance(visibility, SpaceVisibility) else visibility,
        })

    def list_public_spaces(self) -> dict[str, Any]:
        return self._request("GET", "/api/spaces")

    def join_public_space(self, space_id: str, participant_id: str) -> dict[str, Any]:
        return self._request(
            "POST", f"/api/spaces/{quote(space_id, safe='')}/join", {"participant_id": participant_id}
        )

    def invite(self, space_id: str, actor_id: str, invitee_id: str) -> dict[str, Any]:
        return self._request(
            "POST", f"/api/spaces/{quote(space_id, safe='')}/invite",
            {"actor_id": actor_id, "invitee_id": invitee_id},
        )

    def accept_invitation(self, space_id: str, participant_id: str) -> dict[str, Any]:
        return self._request(
            "POST", f"/api/spaces/{quote(space_id, safe='')}/accept-invitation",
            {"participant_id": participant_id},
        )

    def decline_invitation(self, space_id: str, participant_id: str) -> dict[str, Any]:
        return self._request(
            "POST", f"/api/spaces/{quote(space_id, safe='')}/decline-invitation",
            {"participant_id": participant_id},
        )

    def change_visibility(
        self, space_id: str, actor_id: str, visibility: SpaceVisibility | str
    ) -> dict[str, Any]:
        value = visibility.value if isinstance(visibility, SpaceVisibility) else visibility
        return self._request(
            "POST", f"/api/spaces/{quote(space_id, safe='')}/visibility",
            {"actor_id": actor_id, "visibility": value},
        )

    def close_space(self, space_id: str, actor_id: str) -> dict[str, Any]:
        return self._request(
            "POST", f"/api/spaces/{quote(space_id, safe='')}/close", {"actor_id": actor_id}
        )

    def post_message(
        self,
        space_id: str,
        participant_id: str,
        frame: DialogueFrame,
        visibility: MessageVisibility | str = MessageVisibility.MEMBERS_ONLY,
    ) -> dict[str, Any]:
        if not isinstance(frame, DialogueFrame):
            raise TypeError("frame must be a DialogueFrame")
        value = visibility.value if isinstance(visibility, MessageVisibility) else visibility
        return self._request(
            "POST", f"/api/spaces/{quote(space_id, safe='')}/messages",
            {
                "participant_id": participant_id,
                "frame": frame.to_dict(),
                "visibility": value,
            },
        )

    def list_messages(self, space_id: str, participant_id: str) -> dict[str, Any]:
        query = urlencode({"space_id": space_id, "participant_id": participant_id})
        return self._request("GET", "/api/messages?" + query)

    def list_events(self, space_id: str, participant_id: str) -> dict[str, Any]:
        query = urlencode({"space_id": space_id, "participant_id": participant_id})
        return self._request("GET", "/api/events?" + query)
