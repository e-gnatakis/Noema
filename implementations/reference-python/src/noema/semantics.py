"""Experimental data model for NOEMA's semantic and lexicon layer.

This module models terms and interpretations. It deliberately does not infer a
single intended meaning: callers must inspect candidates and explicitly resolve
an interpretation when a downstream operation requires one.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class SemanticModelError(ValueError):
    """Invalid semantic-model data or resolution request."""


class LexiconScope(str, Enum):
    """Descriptive visibility label; not an access-control mechanism."""

    PRIVATE = "private"
    COMMUNITY = "community"
    PUBLIC = "public"


@dataclass(frozen=True, slots=True)
class Provenance:
    """Source metadata for a lexical assertion; fields are not authenticated."""

    source: str
    recorded_by: str
    recorded_at: str | None = None
    note: str | None = None

    def __post_init__(self) -> None:
        if not self.source.strip() or not self.recorded_by.strip():
            raise SemanticModelError("provenance source and recorded_by are required")


@dataclass(frozen=True, slots=True)
class Sense:
    """One participant-defined interpretation of a lexical entry."""

    id: str
    gloss: str
    provenance: Provenance
    concept_ref: str | None = None
    domain_tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.gloss.strip():
            raise SemanticModelError("sense id and gloss are required")
        if len(set(self.domain_tags)) != len(self.domain_tags):
            raise SemanticModelError("domain_tags must not contain duplicates")


@dataclass(frozen=True, slots=True)
class LexicalEntry:
    """A language-tagged lemma with locally identified senses."""

    id: str
    lemma: str
    language: str
    senses: tuple[Sense, ...]

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.lemma.strip() or not self.language.strip():
            raise SemanticModelError("entry id, lemma, and language are required")
        if not self.senses:
            raise SemanticModelError("a lexical entry must contain at least one sense")
        ids = [sense.id for sense in self.senses]
        if len(ids) != len(set(ids)):
            raise SemanticModelError("sense ids must be unique within an entry")


@dataclass(frozen=True, slots=True)
class Lexicon:
    """A participant-owned, versioned collection of lexical entries."""

    id: str
    owner_id: str
    scope: LexiconScope
    revision: int
    entries: tuple[LexicalEntry, ...]
    parent_revision: int | None = None
    forked_from_lexicon_id: str | None = None
    forked_from_revision: int | None = None
    revision_id: str | None = None

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.owner_id.strip():
            raise SemanticModelError("lexicon id and owner_id are required")
        if not isinstance(self.scope, LexiconScope):
            raise SemanticModelError("scope must be a LexiconScope value")
        if isinstance(self.revision, bool) or not isinstance(self.revision, int) or self.revision < 1:
            raise SemanticModelError("revision must be >= 1")
        if self.parent_revision is not None and (
            isinstance(self.parent_revision, bool)
            or not isinstance(self.parent_revision, int)
            or self.parent_revision < 1
            or self.parent_revision >= self.revision
        ):
            raise SemanticModelError(
                "parent_revision must be a positive earlier revision of this lexicon"
            )
        if (self.forked_from_lexicon_id is None) != (
            self.forked_from_revision is None
        ):
            raise SemanticModelError(
                "forked_from_lexicon_id and forked_from_revision must be supplied together"
            )
        if self.forked_from_lexicon_id is not None:
            if not self.forked_from_lexicon_id.strip():
                raise SemanticModelError("forked_from_lexicon_id must not be empty")
            if self.forked_from_lexicon_id == self.id:
                raise SemanticModelError("a lexicon cannot fork from itself")
            if self.forked_from_revision is None or self.forked_from_revision < 1:
                raise SemanticModelError("forked_from_revision must be positive")
        if self.revision_id is not None and (
            len(self.revision_id) != 64
            or any(char not in "0123456789abcdef" for char in self.revision_id)
        ):
            raise SemanticModelError("revision_id must be a lowercase SHA-256 digest")
        ids = [entry.id for entry in self.entries]
        if len(ids) != len(set(ids)):
            raise SemanticModelError("entry ids must be unique within a lexicon")


@dataclass(frozen=True, slots=True)
class SemanticContext:
    """Caller-supplied view of lexicons considered during interpretation.

    ``visible_lexicon_ids`` is assumed to have been authorised upstream; it is
    not a permission check and must never be treated as one.
    """

    id: str
    participant_id: str
    visible_lexicon_ids: tuple[str, ...]
    domain_tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.participant_id.strip():
            raise SemanticModelError("context id and participant_id are required")
        if len(set(self.visible_lexicon_ids)) != len(self.visible_lexicon_ids):
            raise SemanticModelError("visible lexicon ids must be unique")


@dataclass(frozen=True, slots=True)
class LexicalProposal:
    """A participant's proposal; creating it does not change any lexicon."""

    id: str
    proposer_id: str
    lemma: str
    language: str
    proposed_sense: Sense

    def __post_init__(self) -> None:
        if not all(value.strip() for value in (
            self.id, self.proposer_id, self.lemma, self.language
        )):
            raise SemanticModelError(
                "proposal id, proposer_id, lemma, and language are required"
            )


@dataclass(frozen=True, slots=True)
class LexicalAdoption:
    """An explicit acceptance record, not an automatic lexicon mutation."""

    id: str
    proposal_id: str
    adopter_id: str
    lexicon_id: str
    recorded_against_revision: int

    def __post_init__(self) -> None:
        if not all(value.strip() for value in (
            self.id, self.proposal_id, self.adopter_id, self.lexicon_id
        )):
            raise SemanticModelError("adoption identity fields are required")
        if self.recorded_against_revision < 1:
            raise SemanticModelError("adoption revision must be positive")


@dataclass(frozen=True, slots=True)
class LexicalAdaptation:
    """A participant's own variant of a proposal, preserving the source link."""

    id: str
    proposal_id: str
    adapter_id: str
    lexicon_id: str
    recorded_against_revision: int
    adapted_sense: Sense

    def __post_init__(self) -> None:
        if not all(value.strip() for value in (
            self.id, self.proposal_id, self.adapter_id, self.lexicon_id
        )):
            raise SemanticModelError("adaptation identity fields are required")
        if self.recorded_against_revision < 1:
            raise SemanticModelError("adaptation revision must be positive")


@dataclass(frozen=True, slots=True)
class LexicalContestation:
    """A challenge that records disagreement without deleting its target."""

    id: str
    proposal_id: str
    challenger_id: str
    reason: str

    def __post_init__(self) -> None:
        if not all(value.strip() for value in (
            self.id, self.proposal_id, self.challenger_id, self.reason
        )):
            raise SemanticModelError(
                "contestation identity fields and reason are required"
            )


@dataclass(frozen=True, slots=True)
class InterpretationCandidate:
    """One possible sense together with the exact lexicon revision it came from."""

    lexicon_id: str
    lexicon_revision: int
    entry_id: str
    revision_id: str | None
    sense: Sense


@dataclass(frozen=True, slots=True)
class Interpretation:
    """All candidate senses found for a term in one declared context."""

    term: str
    context_id: str
    candidates: tuple[InterpretationCandidate, ...]

    @property
    def is_ambiguous(self) -> bool:
        """Whether more than one candidate is present (zero is unresolved, not ambiguous)."""
        return len(self.candidates) > 1

    @property
    def is_unresolved(self) -> bool:
        """Whether the caller still needs to select exactly one candidate."""
        return len(self.candidates) != 1

    def resolve(
        self,
        sense_id: str,
        *,
        lexicon_id: str | None = None,
        entry_id: str | None = None,
    ) -> InterpretationCandidate:
        """Resolve a candidate, qualifying participant-local IDs when needed.

        Sense IDs are only required to be unique within an entry. If the same
        ID appears in multiple visible entries, callers must supply enough
        of the (lexicon_id, entry_id, sense_id) identity to select one.
        """
        matches = [
            candidate for candidate in self.candidates
            if candidate.sense.id == sense_id
            and (lexicon_id is None or candidate.lexicon_id == lexicon_id)
            and (entry_id is None or candidate.entry_id == entry_id)
        ]
        if len(matches) != 1:
            raise SemanticModelError(
                f"sense {sense_id!r} is not a unique candidate for term {self.term!r}; "
                "qualify it with lexicon_id and entry_id"
            )
        return matches[0]


def interpret(
    term: str,
    context: SemanticContext,
    lexicons: Iterable[Lexicon],
) -> Interpretation:
    """Return all exact-lemma senses visible in the supplied context.

    No ranking, majority vote, or silent disambiguation is performed. The
    context's visible_lexicon_ids are treated as an already-authorized view;
    this function does not implement access control. Domain tags are retained
    but are not yet used to filter candidates.
    """
    if not term.strip():
        raise SemanticModelError("term must not be empty")
    supplied = tuple(lexicons)
    by_id = {lexicon.id: lexicon for lexicon in supplied}
    if len(by_id) != len(supplied):
        raise SemanticModelError("supplied lexicon ids must be unique")
    missing = set(context.visible_lexicon_ids) - set(by_id)
    if missing:
        raise SemanticModelError(
            f"context references unavailable lexicons: {', '.join(sorted(missing))}"
        )
    candidates: list[InterpretationCandidate] = []
    for lexicon_id in context.visible_lexicon_ids:
        lexicon = by_id[lexicon_id]
        for entry in lexicon.entries:
            if entry.lemma == term:
                candidates.extend(
                    InterpretationCandidate(
                        lexicon.id, lexicon.revision, entry.id,
                        lexicon.revision_id, sense
                    )
                    for sense in entry.senses
                )
    return Interpretation(term, context.id, tuple(candidates))
