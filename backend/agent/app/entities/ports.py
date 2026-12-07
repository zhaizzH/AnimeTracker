
from __future__ import annotations

from typing import Protocol, Sequence, runtime_checkable

from app.entities.enums import EntityKind, JobStatus
from app.entities.models import (
    Character,
    Job,
    Person,
)

@runtime_checkable
class PersonRepository(Protocol):

    def upsert_person(self, bangumi_person_id: int, *, name: str, person_type: str, **fields) -> int:
        ...

    def find_by_bangumi_id(self, bangumi_person_id: int) -> Person | None:
        ...

    def upsert_aliases(self, person_id: int, aliases: Sequence[tuple[str, str]]) -> None:
        ...

@runtime_checkable
class CharacterRepository(Protocol):

    def upsert_character(self, bangumi_character_id: int, *, name: str, character_type: str, **fields) -> int:
        ...

    def find_by_bangumi_id(self, bangumi_character_id: int) -> Character | None:
        ...

    def upsert_aliases(self, character_id: int, aliases: Sequence[tuple[str, str]]) -> None:
        ...

@runtime_checkable
class RelationRepository(Protocol):

    def replace_credits(
        self, subject_id: int, credits: Sequence[dict]
    ) -> None:
        ...

    def replace_characters(
        self, subject_id: int, characters: Sequence[dict]
    ) -> None:
        ...

    def replace_actors(
        self, subject_id: int, actors: Sequence[dict]
    ) -> None:
        ...

    def find_subjects_by_person(self, person_id: int) -> list[int]:
        ...

    def find_subjects_by_character(self, character_id: int) -> list[int]:
        ...

@runtime_checkable
class EntityDetailJobRepository(Protocol):

    def enqueue(self, entity_kind: EntityKind, entity_id: int, source_id: int) -> None:
        ...

    def claim_batch(self, batch_size: int, *, lease_seconds: int = 300) -> list[Job]:
        ...

    def mark_completed(self, job_id: int, *, source_hash: str) -> None:
        ...

    def mark_failed(self, job_id: int, *, error_code: str, error_message: str, retry_seconds: int) -> None:
        ...

    def mark_abandoned(self, job_id: int, *, error_code: str, error_message: str) -> None:
        ...

@runtime_checkable
class SearchIndexJobRepository(Protocol):

    def enqueue(
        self,
        entity_kind: EntityKind,
        entity_id: int,
        index_version: str,
        content_hash: str,
        *,
        embedding_model: str,
        embedding_dimensions: int,
        profile_version: str = "v1",
    ) -> JobStatus:
        ...

    def claim_batch(self, batch_size: int, *, lease_seconds: int = 300) -> list[Job]:
        ...

    def mark_completed(self, job_id: int) -> None:
        ...

    def mark_failed(self, job_id: int, *, error_code: str, error_message: str, retry_seconds: int) -> None:
        ...

    def mark_tombstone(self, entity_kind: EntityKind, entity_id: int, index_version: str) -> None:
        ...
