
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.entities.enums import (
    ActorRelation,
    CharacterRelation,
    CharacterType,
    CreditRelation,
    CreditType,
    DetailStatus,
    EntityKind,
    ImageStorageStatus,
    JobStatus,
    JobType,
    PersonType,
)

@dataclass(frozen=True)
class Person:

    id: int
    bangumi_person_id: int
    person_type: PersonType
    name: str
    summary: str | None = None
    career_json: str | None = None
    infobox_json: str | None = None
    image: str | None = None
    image_source_url: str | None = None
    image_storage_status: ImageStorageStatus = ImageStorageStatus.PENDING
    detail_status: DetailStatus = DetailStatus.SUMMARY_ONLY
    source_hash: str | None = None
    source_fetched_at: datetime | None = None
    last_seen_import_id: int | None = None
    source_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None

@dataclass(frozen=True)
class Character:

    id: int
    bangumi_character_id: int
    character_type: CharacterType
    name: str
    summary: str | None = None
    infobox_json: str | None = None
    image: str | None = None
    image_source_url: str | None = None
    image_storage_status: ImageStorageStatus = ImageStorageStatus.PENDING
    detail_status: DetailStatus = DetailStatus.SUMMARY_ONLY
    source_hash: str | None = None
    source_fetched_at: datetime | None = None
    last_seen_import_id: int | None = None
    source_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None

@dataclass(frozen=True)
class PersonAlias:

    id: int
    person_id: int
    name: str
    language: str = "und"
    source: str = "infobox"
    source_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None

@dataclass(frozen=True)
class CharacterAlias:

    id: int
    character_id: int
    name: str
    language: str = "und"
    source: str = "infobox"
    source_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None

@dataclass(frozen=True)
class SubjectPersonCredit:

    id: int
    subject_id: int
    person_id: int | None
    name: str | None
    credit_type: CreditType = CreditType.PERSON
    role: str = ""
    relation: CreditRelation = CreditRelation.MAIN
    sort_order: int = 0
    source_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None

@dataclass(frozen=True)
class SubjectCharacter:

    id: int
    subject_id: int
    character_id: int
    relation: CharacterRelation = CharacterRelation.MAIN
    sort_order: int = 0
    source_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None

@dataclass(frozen=True)
class CharacterActor:

    id: int
    subject_id: int
    character_id: int
    person_id: int
    actor_relation: ActorRelation = ActorRelation.VA
    sort_order: int = 0
    source_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None

@dataclass(frozen=True)
class Job:

    id: int
    type: JobType
    entity_kind: EntityKind
    entity_id: int
    index_version: str = ""
    content_hash: str = ""
    status: JobStatus = JobStatus.PENDING
    attempts: int = 0
    max_attempts: int = 5
    next_retry_at: datetime | None = None
    last_error_code: str | None = None
    last_error_message: str | None = None
    payload_json: str | None = None
    claimed_at: datetime | None = None
    finished_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
