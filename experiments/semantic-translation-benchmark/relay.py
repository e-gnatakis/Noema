"""Blind two-participant semantic relay experiment for the NOEMA pilot.

The sender sees a synthetic source utterance and context. The receiver sees
only the sender's DialogueFrame and submits a structured reconstruction.
Gold labels remain inside the evaluator until the round is scored.

This is a local research harness, not an authenticated or adversary-resistant
experiment service. Participant IDs are caller-supplied claims.
"""
from __future__ import annotations

from dataclasses import dataclass
import uuid
from typing import Any

from noema.dialogue import DialogueFrame, DialogueModelError

from evaluate import evaluate, validate_dataset


@dataclass(frozen=True, slots=True)
class SenderTask:
    round_id: str
    case_id: str
    sender_id: str
    source: str
    context: str


@dataclass(frozen=True, slots=True)
class ReceiverPacket:
    round_id: str
    case_id: str
    sender_id: str
    receiver_id: str
    frame: dict[str, Any]


@dataclass(frozen=True, slots=True)
class RelayScore:
    round_id: str
    case_id: str
    overall_field_accuracy: float
    case_exact_match: bool
    per_field_exact_accuracy: dict[str, float]


@dataclass(slots=True)
class _RoundState:
    case: dict[str, Any]
    sender_id: str
    receiver_id: str
    frame: DialogueFrame | None = None
    prediction: dict[str, Any] | None = None
    score: RelayScore | None = None


class RelayError(ValueError):
    """Invalid participant action or relay state transition."""


class SemanticRelayExperiment:
    """In-memory blind relay using the existing synthetic semantic benchmark."""

    def __init__(self, dataset: dict[str, Any]) -> None:
        validate_dataset(dataset)
        self._dataset = dataset
        self._cases = {case["id"]: case for case in dataset["cases"]}
        self._rounds: dict[str, _RoundState] = {}

    def begin_round(
        self, case_id: str, sender_id: str, receiver_id: str
    ) -> SenderTask:
        if case_id not in self._cases:
            raise RelayError(f"unknown benchmark case: {case_id}")
        if not isinstance(sender_id, str) or not sender_id.strip():
            raise RelayError("sender_id must be non-empty text")
        if not isinstance(receiver_id, str) or not receiver_id.strip():
            raise RelayError("receiver_id must be non-empty text")
        if sender_id == receiver_id:
            raise RelayError("sender and receiver must be distinct participants")

        round_id = uuid.uuid4().hex
        case = self._cases[case_id]
        self._rounds[round_id] = _RoundState(
            case=case, sender_id=sender_id, receiver_id=receiver_id
        )
        return SenderTask(
            round_id=round_id,
            case_id=case_id,
            sender_id=sender_id,
            source=case["source"],
            context=case["context"],
        )

    def submit_frame(
        self, round_id: str, sender_id: str, frame: DialogueFrame | dict[str, Any]
    ) -> ReceiverPacket:
        state = self._require_round(round_id)
        if sender_id != state.sender_id:
            raise RelayError("only the assigned sender may submit the frame")
        if state.frame is not None:
            raise RelayError("sender frame has already been submitted")
        try:
            parsed = (
                frame if isinstance(frame, DialogueFrame)
                else DialogueFrame.from_dict(frame)
            )
        except (DialogueModelError, TypeError) as exc:
            raise RelayError(f"invalid DialogueFrame: {exc}") from exc
        if parsed.speaker_id != sender_id:
            raise RelayError("DialogueFrame speaker_id must match the sender claim")

        state.frame = parsed
        # The receiver receives only the articulated frame and routing labels.
        # Source text, context and gold annotations remain evaluator-side.
        return ReceiverPacket(
            round_id=round_id,
            case_id=state.case["id"],
            sender_id=state.sender_id,
            receiver_id=state.receiver_id,
            frame=parsed.to_dict(),
        )

    def submit_prediction(
        self, round_id: str, receiver_id: str, prediction: dict[str, Any]
    ) -> RelayScore:
        state = self._require_round(round_id)
        if receiver_id != state.receiver_id:
            raise RelayError("only the assigned receiver may submit a reconstruction")
        if state.frame is None:
            raise RelayError("sender must submit a frame before receiver reconstruction")
        if state.score is not None:
            raise RelayError("this round has already been scored")
        if not isinstance(prediction, dict):
            raise RelayError("prediction must be an object")

        scored = evaluate(
            {
                "benchmark_version": self._dataset.get("benchmark_version"),
                "cases": [state.case],
            },
            {state.case["id"]: prediction},
        )
        state.prediction = dict(prediction)
        state.score = RelayScore(
            round_id=round_id,
            case_id=state.case["id"],
            overall_field_accuracy=scored["overall_field_accuracy"],
            case_exact_match=(
                scored["case_exact_match_rate"] == 1.0
            ),
            per_field_exact_accuracy=scored["per_field_exact_accuracy"],
        )
        return state.score

    def reveal_after_scoring(self, round_id: str) -> dict[str, Any]:
        """Reveal source and gold only after the receiver has committed a result."""
        state = self._require_round(round_id)
        if state.score is None or state.prediction is None:
            raise RelayError("gold annotations are withheld until the round is scored")
        return {
            "case_id": state.case["id"],
            "source": state.case["source"],
            "context": state.case["context"],
            "gold": state.case["gold"],
            "prediction": state.prediction,
            "score": {
                "overall_field_accuracy": state.score.overall_field_accuracy,
                "case_exact_match": state.score.case_exact_match,
                "per_field_exact_accuracy": state.score.per_field_exact_accuracy,
            },
        }

    def _require_round(self, round_id: str) -> _RoundState:
        if not isinstance(round_id, str) or round_id not in self._rounds:
            raise RelayError("unknown relay round")
        return self._rounds[round_id]
