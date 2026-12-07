
from __future__ import annotations

from enum import StrEnum

class PersonType(StrEnum):

    PERSON = "PERSON"
    COMPANY = "COMPANY"
    GROUP = "GROUP"

class CharacterType(StrEnum):

    CHARACTER = "CHARACTER"
    ORGANIZATION = "ORGANIZATION"

class DetailStatus(StrEnum):

    SUMMARY_ONLY = "SUMMARY_ONLY"
    PENDING = "PENDING"
    COMPLETE = "COMPLETE"
    FAILED = "FAILED"

class ImageStorageStatus(StrEnum):

    PENDING = "PENDING"
    STORED = "STORED"
    FAILED = "FAILED"
    ABSENT = "ABSENT"

class CreditRelation(StrEnum):

    MAIN = "MAIN"
    SUB = "SUB"

class CreditType(StrEnum):

    PERSON = "PERSON"
    ORGANIZATION = "ORGANIZATION"

class CharacterRelation(StrEnum):

    MAIN = "MAIN"
    SUPPORTING = "SUPPORTING"
    GUEST = "GUEST"

class ActorRelation(StrEnum):

    VA = "VA"
    ACTOR = "ACTOR"

class JobType(StrEnum):

    ENTITY_DETAIL = "ENTITY_DETAIL"
    SEARCH_INDEX = "SEARCH_INDEX"
    RAG_INDEX = "RAG_INDEX"

class EntityKind(StrEnum):

    SUBJECT = "SUBJECT"
    EPISODE = "EPISODE"
    PERSON = "PERSON"
    CHARACTER = "CHARACTER"

class JobStatus(StrEnum):

    PENDING = "PENDING"
    CLAIMED = "CLAIMED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ABANDONED = "ABANDONED"
    TOMBSTONE = "TOMBSTONE"
