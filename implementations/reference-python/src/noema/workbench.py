"""Local-only HTTP workbench for inspecting NOEMA dialogue frames.

The browser keeps source-language text in its own tab memory. This service
accepts only a candidate DialogueFrame JSON document and never logs request
bodies. It binds to loopback only and is intended for local development.
"""
from __future__ import annotations

import argparse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .dialogue import (
    MAX_DIALOGUE_JSON_BYTES,
    DialogueFrame,
    DialogueModelError,
    Proposition,
)


_STATIC_ROOT = Path(__file__).with_name("workbench_static")
_SECURITY_HEADERS = {
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self'; style-src 'self'; "
        "connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
    ),
}


def _sense_summary(sense: Any) -> dict[str, str]:
    return {
        "lexicon_id": sense.lexicon_id,
        "revision_id": sense.revision_id,
        "entry_id": sense.entry_id,
        "sense_id": sense.sense_id,
    }


def _concept_summary(concept: Any) -> dict[str, Any]:
    return {
        "term": concept.term,
        "language": concept.language,
        "candidate_senses": [
            _sense_summary(candidate) for candidate in concept.candidates
        ],
        "selected_sense": (
            _sense_summary(concept.selected) if concept.selected is not None else None
        ),
        "is_unresolved": len(concept.candidates) > 1 and concept.selected is None,
    }


def _proposition_summary(proposition: Proposition) -> dict[str, Any]:
    return {
        "predicate": _concept_summary(proposition.predicate),
        "arguments": [
            {
                "role": argument.role,
                "value": argument.value,
                "kind": argument.kind.value,
                "reference_id": argument.reference_id,
            }
            for argument in proposition.arguments
        ],
    }


def inspect_frame(frame: DialogueFrame) -> dict[str, Any]:
    """Project a validated frame into a concise, human-readable inspection.

    This summary contains only fields already present in the intentionally
    shared frame. It never includes source text or participant internals.
    """
    if frame.proposition is not None:
        content = {
            "kind": "proposition",
            **_proposition_summary(frame.proposition),
        }
    else:
        condition = frame.condition
        # DialogueFrame validation guarantees exactly one content form.
        content = {
            "kind": "condition",
            "operator": condition.operator.value,
            "left": _proposition_summary(condition.left),
            "right": _proposition_summary(condition.right),
        }

    attribution = None
    if frame.attribution is not None:
        attribution = {
            "source_participant_id": frame.attribution.source_participant_id,
            "mode": frame.attribution.mode.value,
        }

    return {
        "frame_id": frame.id,
        "speaker_id": frame.speaker_id,
        "act": frame.act.value,
        "polarity": frame.polarity.value,
        "modality": frame.modality.value,
        "epistemic_status": frame.epistemic_status.value,
        "attribution": attribution,
        "content": content,
        "references": [
            {
                "id": reference.id,
                "status": reference.status.value,
                "label": reference.label,
                "target_id": reference.target_id,
            }
            for reference in frame.references
        ],
        "uncertainties": [
            {
                "dimension": uncertainty.dimension.value,
                "note": uncertainty.note,
                "alternatives": list(uncertainty.alternatives),
            }
            for uncertainty in frame.uncertainties
        ],
        "context_id": frame.context_id,
    }


def _make_handler() -> type[SimpleHTTPRequestHandler]:
    class WorkbenchHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, directory=str(_STATIC_ROOT), **kwargs)

        def end_headers(self) -> None:
            for name, value in _SECURITY_HEADERS.items():
                self.send_header(name, value)
            super().end_headers()

        def log_message(self, format_string: str, *args: Any) -> None:
            # Do not log request lines or payload-related diagnostics. Source
            # text never reaches this server, but logs are disabled by design.
            return

        def list_directory(self, path: str) -> None:
            self.send_error(404, "Directory listing is disabled")
            return None

        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            body = json.dumps(
                payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urlsplit(self.path).path
            if path == "/api/health":
                self._send_json(
                    200,
                    {"status": "ok", "schema_version": "0.1"},
                )
                return
            if path.startswith("/api/"):
                self._send_json(404, {"error": "Unknown API route"})
                return
            super().do_GET()

        def do_POST(self) -> None:
            path = urlsplit(self.path).path
            if path != "/api/inspect":
                self._send_json(404, {"error": "Unknown API route"})
                return

            content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            if content_type != "application/json":
                self._send_json(415, {"error": "Content-Type must be application/json"})
                return

            raw_length = self.headers.get("Content-Length")
            if raw_length is None:
                self._send_json(411, {"error": "Content-Length is required"})
                return
            try:
                content_length = int(raw_length)
            except ValueError:
                self._send_json(400, {"error": "Invalid Content-Length"})
                return
            if content_length < 0:
                self._send_json(400, {"error": "Invalid Content-Length"})
                return
            if content_length > MAX_DIALOGUE_JSON_BYTES:
                self._send_json(413, {"error": "Dialogue frame exceeds the 1 MB limit"})
                return

            body = self.rfile.read(content_length)
            if len(body) != content_length:
                self._send_json(400, {"error": "Incomplete request body"})
                return
            try:
                source = body.decode("utf-8")
                frame = DialogueFrame.from_json(source)
            except (UnicodeDecodeError, DialogueModelError) as exc:
                self._send_json(400, {"error": str(exc)})
                return

            self._send_json(
                200,
                {
                    "canonical_json": frame.to_json(),
                    "summary": inspect_frame(frame),
                },
            )

    return WorkbenchHandler


class _LoopbackThreadingHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def create_server(port: int = 8765) -> ThreadingHTTPServer:
    """Create the workbench server on loopback; public binding is not supported."""
    if isinstance(port, bool) or not isinstance(port, int) or not 0 <= port <= 65535:
        raise ValueError("port must be an integer between 0 and 65535")
    if not _STATIC_ROOT.is_dir():
        raise RuntimeError(f"Workbench assets are missing: {_STATIC_ROOT}")
    return _LoopbackThreadingHTTPServer(
        ("127.0.0.1", port),
        _make_handler(),
    )


def main() -> None:
    """Run the local workbench; it cannot be bound to a public interface."""
    parser = argparse.ArgumentParser(description="Run the local NOEMA translation workbench")
    parser.add_argument("--port", type=int, default=8765)
    arguments = parser.parse_args()
    server = create_server(arguments.port)
    print(f"NOEMA local workbench: http://127.0.0.1:{server.server_address[1]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
