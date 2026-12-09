"""Experimental model for provisional, not-yet-lexical representations.

This records only what a participant or interface explicitly supplies. It does
not claim to inspect or model private mental states.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple


class Articulation(str, Enum):
    UNNAMED = "unnamed"
    TENTATIVE = "tentative"
    ARTICULATED = "articulated"


@dataclass(frozen=True)
class RepresentationForm:
    modality: str
    content: str

    def __post_init__(self) -> None:
        if not self.modality.strip():
            raise ValueError("modality must not be empty")
        if not self.content.strip():
            raise ValueError("representation content must not be empty")


@dataclass(frozen=True)
class Relation:
    subject: str
    predicate: str
    object: str

    def __post_init__(self) -> None:
        if not all(part.strip() for part in (self.subject, self.predicate, self.object)):
            raise ValueError("relation subject, predicate, and object must not be empty")


@dataclass(frozen=True)
class ProvisionalRepresentation:
    """A participant-authored record that need not have a lexical name."""

    participant_id: str
    artifact_id: str
    revision: int
    articulation: Articulation
    distinctions: Tuple[str, ...] = ()
    forms: Tuple[RepresentationForm, ...] = ()
    relations: Tuple[Relation, ...] = ()
    provisional_label: Optional[str] = None
    uncertainty_note: Optional[str] = None
    parent_revision: Optional[int] = None

    def __post_init__(self) -> None:
        if not self.participant_id.strip() or not self.artifact_id.strip():
            raise ValueError("participant_id and artifact_id must not be empty")
        if self.revision < 1:
            raise ValueError("revision must be positive")
        if self.parent_revision is not None and not (0 < self.parent_revision < self.revision):
            raise ValueError("parent_revision must be positive and older than revision")
        if any(not item.strip() for item in self.distinctions):
            raise ValueError("distinctions must not contain empty strings")
        if self.provisional_label is not None and not self.provisional_label.strip():
            raise ValueError("provisional_label must be non-empty when supplied")
        if self.uncertainty_note is not None and not self.uncertainty_note.strip():
            raise ValueError("uncertainty_note must be non-empty when supplied")
        if not (self.distinctions or self.forms or self.relations):
            raise ValueError("an artifact needs at least one supplied distinction, form, or relation")
        if self.articulation is Articulation.ARTICULATED and not self.provisional_label:
            raise ValueError("articulated records require a label in this experiment")

    def to_dict(self) -> dict:
        """Return a deterministic, JSON-compatible representation."""
        return {
            "participant_id": self.participant_id,
            "artifact_id": self.artifact_id,
            "revision": self.revision,
            "parent_revision": self.parent_revision,
            "articulation": self.articulation.value,
            "provisional_label": self.provisional_label,
            "distinctions": list(self.distinctions),
            "forms": [{"modality": f.modality, "content": f.content} for f in self.forms],
            "relations": [
                {"subject": r.subject, "predicate": r.predicate, "object": r.object}
                for r in self.relations
            ],
            "uncertainty_note": self.uncertainty_note,
        }
