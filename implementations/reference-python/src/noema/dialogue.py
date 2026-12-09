"""Typed, privacy-minimising dialogue representation for NOEMA draft 0.1.

This is a semantic interchange model for tools and participants. It is not
the final NOEMA surface syntax, a transport protocol, or an authentication
mechanism. Only deliberately shared semantic content belongs in a frame.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import json
from typing import Any


MAX_DIALOGUE_JSON_BYTES = 1_000_000
DIALOGUE_SCHEMA_VERSION = "0.1"


class DialogueModelError(ValueError):
    """Invalid dialogue data or unsupported interchange representation."""


class DialogueAct(str, Enum):
    ASSERTION = "assertion"
    QUESTION = "question"
    DIRECTIVE = "directive"
    PROPOSAL = "proposal"
    COMMITMENT = "commitment"
    RESPONSE = "response"


class Polarity(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"


class Modality(str, Enum):
    ACTUAL = "actual"
    POSSIBLE = "possible"
    NECESSARY = "necessary"
    PERMITTED = "permitted"
    REQUIRED = "required"
    PROHIBITED = "prohibited"
    DESIRED = "desired"
    UNCERTAIN = "uncertain"


class EpistemicStatus(str, Enum):
    ASSERTED = "asserted"
    OBSERVED = "observed"
    REPORTED = "reported"
    INFERRED = "inferred"
    HYPOTHETICAL = "hypothetical"
    UNKNOWN = "unknown"


class AttributionMode(str, Enum):
    DIRECT = "direct"
    REPORTED = "reported"
    QUOTED = "quoted"
    INFERRED = "inferred"


class ConditionOperator(str, Enum):
    IF = "if"
    ONLY_IF = "only_if"
    UNLESS = "unless"
    IFF = "iff"


class ArgumentKind(str, Enum):
    TEXT = "text"
    ENTITY = "entity"
    PARTICIPANT = "participant"
    NUMBER = "number"
    BOOLEAN = "boolean"
    LEXICAL_REFERENCE = "lexical_reference"


class ReferenceStatus(str, Enum):
    RESOLVED = "resolved"
    UNRESOLVED = "unresolved"


class UncertaintyDimension(str, Enum):
    MEANING = "meaning"
    REFERENCE = "reference"
    SCOPE = "scope"
    ATTRIBUTION = "attribution"
    MODALITY = "modality"
    TEMPORAL = "temporal"
    OTHER = "other"


def _require_text(value: object, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise DialogueModelError(f"{field} must be non-empty text")


def _require_optional_text(value: object, field: str) -> None:
    if value is not None:
        _require_text(value, field)


def _require_enum(value: object, enum_type: type[Enum], field: str) -> None:
    if not isinstance(value, enum_type):
        raise DialogueModelError(f"{field} must be a {enum_type.__name__} value")


def _require_tuple(value: object, field: str, item_type: type) -> None:
    if not isinstance(value, tuple) or not all(
        isinstance(item, item_type) for item in value
    ):
        raise DialogueModelError(f"{field} must be a tuple of {item_type.__name__} values")


def _expect_keys(value: object, keys: set[str], field: str) -> dict[str, Any]:
    if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
        raise DialogueModelError(f"{field} must be an object with string keys")
    actual = set(value)
    missing = keys - actual
    unknown = actual - keys
    if missing or unknown:
        details = []
        if missing:
            details.append(f"missing keys: {', '.join(sorted(missing))}")
        if unknown:
            details.append(f"unknown keys: {', '.join(sorted(unknown))}")
        raise DialogueModelError(f"Invalid {field} schema ({'; '.join(details)})")
    return value


def _parse_enum(value: object, enum_type: type[Enum], field: str) -> Enum:
    if not isinstance(value, str):
        raise DialogueModelError(f"{field} must be text")
    try:
        return enum_type(value)
    except ValueError as exc:
        raise DialogueModelError(f"Unknown {field}: {value!r}") from exc


def _parse_text_tuple(value: object, field: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item.strip() for item in value
    ):
        raise DialogueModelError(f"{field} must be an array of non-empty strings")
    if len(set(value)) != len(value):
        raise DialogueModelError(f"{field} must not contain duplicates")
    return tuple(value)


@dataclass(frozen=True, slots=True)
class SenseReference:
    """A version-specific pointer to a sense in a participant-owned lexicon."""

    lexicon_id: str
    revision_id: str
    entry_id: str
    sense_id: str

    def __post_init__(self) -> None:
        for field in ("lexicon_id", "entry_id", "sense_id"):
            _require_text(getattr(self, field), field)
        if (
            not isinstance(self.revision_id, str)
            or len(self.revision_id) != 64
            or any(character not in "0123456789abcdef" for character in self.revision_id)
        ):
            raise DialogueModelError("revision_id must be a lowercase SHA-256 digest")

    def to_dict(self) -> dict[str, str]:
        return {
            "lexicon_id": self.lexicon_id,
            "revision_id": self.revision_id,
            "entry_id": self.entry_id,
            "sense_id": self.sense_id,
        }


@dataclass(frozen=True, slots=True)
class ConceptRef:
    """A term with zero or more candidate senses and an optional explicit choice."""

    term: str
    language: str
    candidates: tuple[SenseReference, ...] = ()
    selected: SenseReference | None = None

    def __post_init__(self) -> None:
        _require_text(self.term, "concept term")
        _require_text(self.language, "concept language")
        _require_tuple(self.candidates, "concept candidates", SenseReference)
        if len(set(self.candidates)) != len(self.candidates):
            raise DialogueModelError("concept candidates must be unique")
        if self.selected is not None:
            if not isinstance(self.selected, SenseReference):
                raise DialogueModelError("selected must be a SenseReference value")
            if self.selected not in self.candidates:
                raise DialogueModelError("selected sense must be one of the candidates")

    def to_dict(self) -> dict[str, Any]:
        return {
            "term": self.term,
            "language": self.language,
            "candidates": [candidate.to_dict() for candidate in self.candidates],
            "selected": self.selected.to_dict() if self.selected is not None else None,
        }


@dataclass(frozen=True, slots=True)
class SemanticArgument:
    """One role/value pair in a proposition; values remain explicitly typed."""

    role: str
    value: str
    kind: ArgumentKind = ArgumentKind.TEXT
    reference_id: str | None = None

    def __post_init__(self) -> None:
        _require_text(self.role, "argument role")
        _require_text(self.value, "argument value")
        _require_enum(self.kind, ArgumentKind, "argument kind")
        _require_optional_text(self.reference_id, "argument reference_id")

    def to_dict(self) -> dict[str, Any]:
        return {
            "role": self.role,
            "value": self.value,
            "kind": self.kind.value,
            "reference_id": self.reference_id,
        }


@dataclass(frozen=True, slots=True)
class Proposition:
    """A predicate and its ordered semantic arguments."""

    predicate: ConceptRef
    arguments: tuple[SemanticArgument, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.predicate, ConceptRef):
            raise DialogueModelError("proposition predicate must be a ConceptRef")
        _require_tuple(self.arguments, "proposition arguments", SemanticArgument)

    def to_dict(self) -> dict[str, Any]:
        return {
            "predicate": self.predicate.to_dict(),
            "arguments": [argument.to_dict() for argument in self.arguments],
        }


@dataclass(frozen=True, slots=True)
class Attribution:
    """Identifies whose claim is being conveyed, separately from the speaker."""

    source_participant_id: str
    mode: AttributionMode

    def __post_init__(self) -> None:
        _require_text(self.source_participant_id, "attribution source_participant_id")
        _require_enum(self.mode, AttributionMode, "attribution mode")

    def to_dict(self) -> dict[str, str]:
        return {
            "source_participant_id": self.source_participant_id,
            "mode": self.mode.value,
        }


@dataclass(frozen=True, slots=True)
class Condition:
    """An explicitly directed conditional relation; no converse is implied."""

    operator: ConditionOperator
    antecedent: Proposition
    consequent: Proposition

    def __post_init__(self) -> None:
        _require_enum(self.operator, ConditionOperator, "condition operator")
        if not isinstance(self.antecedent, Proposition):
            raise DialogueModelError("condition antecedent must be a Proposition")
        if not isinstance(self.consequent, Proposition):
            raise DialogueModelError("condition consequent must be a Proposition")

    def to_dict(self) -> dict[str, Any]:
        return {
            "operator": self.operator.value,
            "antecedent": self.antecedent.to_dict(),
            "consequent": self.consequent.to_dict(),
        }


@dataclass(frozen=True, slots=True)
class Reference:
    """A discourse reference that may remain unresolved without invented targets."""

    id: str
    status: ReferenceStatus
    label: str | None = None
    target_id: str | None = None

    def __post_init__(self) -> None:
        _require_text(self.id, "reference id")
        _require_enum(self.status, ReferenceStatus, "reference status")
        _require_optional_text(self.label, "reference label")
        _require_optional_text(self.target_id, "reference target_id")
        if self.status is ReferenceStatus.RESOLVED and self.target_id is None:
            raise DialogueModelError("a resolved reference requires target_id")
        if self.status is ReferenceStatus.UNRESOLVED and self.target_id is not None:
            raise DialogueModelError("an unresolved reference cannot have target_id")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "status": self.status.value,
            "label": self.label,
            "target_id": self.target_id,
        }


@dataclass(frozen=True, slots=True)
class Uncertainty:
    """A concise, shareable uncertainty note, not a private-reasoning transcript."""

    dimension: UncertaintyDimension
    note: str
    alternatives: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _require_enum(self.dimension, UncertaintyDimension, "uncertainty dimension")
        _require_text(self.note, "uncertainty note")
        if not isinstance(self.alternatives, tuple) or not all(
            isinstance(item, str) and item.strip() for item in self.alternatives
        ):
            raise DialogueModelError("uncertainty alternatives must be a tuple of non-empty strings")
        if len(set(self.alternatives)) != len(self.alternatives):
            raise DialogueModelError("uncertainty alternatives must not contain duplicates")

    def to_dict(self) -> dict[str, Any]:
        return {
            "dimension": self.dimension.value,
            "note": self.note,
            "alternatives": list(self.alternatives),
        }


@dataclass(frozen=True, slots=True)
class DialogueFrame:
    """One intentionally shared communicative act and its semantic structure.

    The frame deliberately has no source-text, hidden-reasoning, private-prompt,
    private-memory or internal-state field. Such material is not a participation
    requirement and belongs outside this interchange model.
    """

    id: str
    speaker_id: str
    act: DialogueAct
    proposition: Proposition | None = None
    condition: Condition | None = None
    polarity: Polarity = Polarity.POSITIVE
    modality: Modality = Modality.ACTUAL
    epistemic_status: EpistemicStatus = EpistemicStatus.ASSERTED
    attribution: Attribution | None = None
    references: tuple[Reference, ...] = ()
    uncertainties: tuple[Uncertainty, ...] = ()
    context_id: str | None = None
    schema_version: str = DIALOGUE_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require_text(self.id, "dialogue frame id")
        _require_text(self.speaker_id, "dialogue frame speaker_id")
        _require_enum(self.act, DialogueAct, "dialogue act")
        _require_enum(self.polarity, Polarity, "dialogue polarity")
        _require_enum(self.modality, Modality, "dialogue modality")
        _require_enum(self.epistemic_status, EpistemicStatus, "epistemic status")
        if (self.proposition is None) == (self.condition is None):
            raise DialogueModelError("exactly one of proposition or condition is required")
        if self.proposition is not None and not isinstance(self.proposition, Proposition):
            raise DialogueModelError("proposition must be a Proposition value")
        if self.condition is not None and not isinstance(self.condition, Condition):
            raise DialogueModelError("condition must be a Condition value")
        if self.attribution is not None and not isinstance(self.attribution, Attribution):
            raise DialogueModelError("attribution must be an Attribution value")
        _require_tuple(self.references, "dialogue references", Reference)
        _require_tuple(self.uncertainties, "dialogue uncertainties", Uncertainty)
        _require_optional_text(self.context_id, "dialogue context_id")
        if self.schema_version != DIALOGUE_SCHEMA_VERSION:
            raise DialogueModelError(
                f"unsupported dialogue schema version: {self.schema_version!r}"
            )

    def to_dict(self) -> dict[str, Any]:
        """Return the exact public schema; no private or source fields are added."""
        return {
            "schema_version": self.schema_version,
            "id": self.id,
            "speaker_id": self.speaker_id,
            "act": self.act.value,
            "proposition": self.proposition.to_dict() if self.proposition is not None else None,
            "condition": self.condition.to_dict() if self.condition is not None else None,
            "polarity": self.polarity.value,
            "modality": self.modality.value,
            "epistemic_status": self.epistemic_status.value,
            "attribution": self.attribution.to_dict() if self.attribution is not None else None,
            "references": [reference.to_dict() for reference in self.references],
            "uncertainties": [uncertainty.to_dict() for uncertainty in self.uncertainties],
            "context_id": self.context_id,
        }

    def to_json(self) -> str:
        """Serialise deterministically for hashing, storage and agent interchange."""
        try:
            return json.dumps(
                self.to_dict(),
                ensure_ascii=False,
                allow_nan=False,
                sort_keys=True,
                separators=(",", ":"),
            )
        except (TypeError, ValueError) as exc:
            raise DialogueModelError(f"dialogue frame cannot be serialised: {exc}") from exc

    @classmethod
    def from_json(cls, value: str) -> "DialogueFrame":
        """Parse bounded JSON and reject duplicate keys and non-standard constants."""
        if not isinstance(value, str):
            raise DialogueModelError("dialogue JSON input must be text")
        try:
            encoded = value.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise DialogueModelError("dialogue JSON contains invalid Unicode") from exc
        if len(encoded) > MAX_DIALOGUE_JSON_BYTES:
            raise DialogueModelError(
                f"dialogue JSON exceeds {MAX_DIALOGUE_JSON_BYTES} bytes"
            )

        def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
            result: dict[str, Any] = {}
            for key, item in pairs:
                if key in result:
                    raise DialogueModelError(f"duplicate JSON object key: {key}")
                result[key] = item
            return result

        def reject_constant(constant: str) -> None:
            raise DialogueModelError(f"non-standard JSON constant: {constant}")

        try:
            parsed = json.loads(
                value,
                object_pairs_hook=unique_object,
                parse_constant=reject_constant,
            )
        except DialogueModelError:
            raise
        except (json.JSONDecodeError, RecursionError, ValueError) as exc:
            raise DialogueModelError(f"invalid dialogue JSON: {exc}") from exc
        return cls.from_dict(parsed)

    @classmethod
    def from_dict(cls, value: object) -> "DialogueFrame":
        """Validate an exact schema before constructing nested immutable values."""
        keys = {
            "schema_version", "id", "speaker_id", "act", "proposition", "condition",
            "polarity", "modality", "epistemic_status", "attribution", "references",
            "uncertainties", "context_id",
        }
        data = _expect_keys(value, keys, "dialogue frame")
        if data["schema_version"] != DIALOGUE_SCHEMA_VERSION:
            raise DialogueModelError(
                f"unsupported dialogue schema version: {data['schema_version']!r}"
            )

        proposition = (
            _parse_proposition(data["proposition"])
            if data["proposition"] is not None else None
        )
        condition = (
            _parse_condition(data["condition"])
            if data["condition"] is not None else None
        )
        attribution = (
            _parse_attribution(data["attribution"])
            if data["attribution"] is not None else None
        )
        if not isinstance(data["references"], list):
            raise DialogueModelError("dialogue references must be an array")
        if not isinstance(data["uncertainties"], list):
            raise DialogueModelError("dialogue uncertainties must be an array")

        return cls(
            id=data["id"],
            speaker_id=data["speaker_id"],
            act=_parse_enum(data["act"], DialogueAct, "dialogue act"),
            proposition=proposition,
            condition=condition,
            polarity=_parse_enum(data["polarity"], Polarity, "dialogue polarity"),
            modality=_parse_enum(data["modality"], Modality, "dialogue modality"),
            epistemic_status=_parse_enum(
                data["epistemic_status"], EpistemicStatus, "epistemic status"
            ),
            attribution=attribution,
            references=tuple(_parse_reference(item) for item in data["references"]),
            uncertainties=tuple(
                _parse_uncertainty(item) for item in data["uncertainties"]
            ),
            context_id=data["context_id"],
            schema_version=data["schema_version"],
        )


def _parse_sense_reference(value: object) -> SenseReference:
    data = _expect_keys(
        value, {"lexicon_id", "revision_id", "entry_id", "sense_id"}, "sense reference"
    )
    return SenseReference(**data)


def _parse_concept_ref(value: object) -> ConceptRef:
    data = _expect_keys(value, {"term", "language", "candidates", "selected"}, "concept")
    if not isinstance(data["candidates"], list):
        raise DialogueModelError("concept candidates must be an array")
    candidates = tuple(_parse_sense_reference(item) for item in data["candidates"])
    selected = (
        _parse_sense_reference(data["selected"])
        if data["selected"] is not None else None
    )
    return ConceptRef(data["term"], data["language"], candidates, selected)


def _parse_argument(value: object) -> SemanticArgument:
    data = _expect_keys(
        value, {"role", "value", "kind", "reference_id"}, "semantic argument"
    )
    return SemanticArgument(
        role=data["role"],
        value=data["value"],
        kind=_parse_enum(data["kind"], ArgumentKind, "argument kind"),
        reference_id=data["reference_id"],
    )


def _parse_proposition(value: object) -> Proposition:
    data = _expect_keys(value, {"predicate", "arguments"}, "proposition")
    if not isinstance(data["arguments"], list):
        raise DialogueModelError("proposition arguments must be an array")
    return Proposition(
        predicate=_parse_concept_ref(data["predicate"]),
        arguments=tuple(_parse_argument(item) for item in data["arguments"]),
    )


def _parse_attribution(value: object) -> Attribution:
    data = _expect_keys(
        value, {"source_participant_id", "mode"}, "attribution"
    )
    return Attribution(
        source_participant_id=data["source_participant_id"],
        mode=_parse_enum(data["mode"], AttributionMode, "attribution mode"),
    )


def _parse_condition(value: object) -> Condition:
    data = _expect_keys(
        value, {"operator", "antecedent", "consequent"}, "condition"
    )
    return Condition(
        operator=_parse_enum(data["operator"], ConditionOperator, "condition operator"),
        antecedent=_parse_proposition(data["antecedent"]),
        consequent=_parse_proposition(data["consequent"]),
    )


def _parse_reference(value: object) -> Reference:
    data = _expect_keys(
        value, {"id", "status", "label", "target_id"}, "reference"
    )
    return Reference(
        id=data["id"],
        status=_parse_enum(data["status"], ReferenceStatus, "reference status"),
        label=data["label"],
        target_id=data["target_id"],
    )


def _parse_uncertainty(value: object) -> Uncertainty:
    data = _expect_keys(
        value, {"dimension", "note", "alternatives"}, "uncertainty"
    )
    return Uncertainty(
        dimension=_parse_enum(
            data["dimension"], UncertaintyDimension, "uncertainty dimension"
        ),
        note=data["note"],
        alternatives=_parse_text_tuple(data["alternatives"], "uncertainty alternatives"),
    )
