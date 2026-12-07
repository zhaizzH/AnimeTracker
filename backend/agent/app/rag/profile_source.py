
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import text

from app.rag.schemas import SubjectProfileSource

def split_values(value: object) -> tuple[str, ...]:
    return tuple(item for item in str(value or "").split("\n") if item)

def _optional_int(value: object) -> int | None:
    return None if value is None else int(value)

def _optional_float(value: object) -> float | None:
    return None if value is None else float(value)

@dataclass(frozen=True)
class SubjectIndexMeta:

    year: int | None
    quarter: int | None
    score: float | None
    rating_total: int | None
    collection_total: int | None
    air_status: str
    type: int
    nsfw: bool

@dataclass(frozen=True)
class SubjectProfileRow:
    subject_id: int
    source: SubjectProfileSource
    meta: SubjectIndexMeta

_PROFILE_SQL = (
    "SELECT s.id AS subject_id, s.name AS title, s.summary, "
    "(SELECT GROUP_CONCAT(name ORDER BY name SEPARATOR '\\n') FROM subject_alias WHERE subject_id=s.id AND source_active=1) AS aliases, "
    "(SELECT GROUP_CONCAT(name ORDER BY name SEPARATOR '\\n') FROM subject_meta_tag WHERE subject_id=s.id AND source_active=1) AS meta_tags, "
    "(SELECT GROUP_CONCAT(CONCAT(spc.role, '：', IFNULL(p.name, spc.name)) ORDER BY spc.sort_order, IFNULL(p.name, spc.name) SEPARATOR '\\n') FROM subject_person_credit spc LEFT JOIN person p ON p.id=spc.person_id WHERE spc.subject_id=s.id AND spc.source_active=1) AS credits, "
    "(SELECT GROUP_CONCAT(CONCAT(sr.relation, '：', related.name) ORDER BY related.name SEPARATOR '\\n') "
    " FROM subject_relation sr JOIN subject related ON related.id=sr.related_subject_id WHERE sr.subject_id=s.id) AS relations, "
    "YEAR(s.air_date) AS year, QUARTER(s.air_date) AS quarter, s.score, s.rating_total, s.collection_total, "
    "CASE "
    "WHEN s.air_date IS NULL THEN 'unknown' "
    "WHEN s.air_date > CURDATE() THEN 'upcoming' "
    "WHEN EXISTS (SELECT 1 FROM episode e WHERE e.subject_id=s.id AND e.status='NA') THEN 'airing' "
    "ELSE 'finished' "
    "END AS air_status, "
    "s.type, s.nsfw "
    "FROM subject s WHERE s.id=:subject_id"
)

_INDEXABLE_PREDICATE = " AND s.type=2 AND s.nsfw=0"

_TRUSTED_TAG_SQL = (
    "SELECT current_tag.name FROM subject_tag current_tag JOIN "
    "(SELECT name, COUNT(DISTINCT subject_id) AS coverage, SUM(count) AS total_count FROM subject_tag GROUP BY name) stats "
    "ON stats.name=current_tag.name WHERE current_tag.subject_id=:subject_id "
    "AND CHAR_LENGTH(current_tag.name)<=24 AND stats.coverage>=3 AND stats.total_count>=:min_count "
    "ORDER BY current_tag.name"
)

class SubjectProfileQuery:

    def __init__(self, session, *, trusted_tag_min_count: int) -> None:
        self._session = session
        self._trusted_tag_min_count = trusted_tag_min_count

    def read(self, subject_id: int, *, indexable_only: bool = False) -> SubjectProfileRow | None:
        sql = _PROFILE_SQL + (_INDEXABLE_PREDICATE if indexable_only else "")
        row = self._session.execute(text(sql), {"subject_id": subject_id}).mappings().one_or_none()
        if row is None:
            return None
        trusted = self._session.execute(
            text(_TRUSTED_TAG_SQL),
            {"subject_id": subject_id, "min_count": self._trusted_tag_min_count},
        ).scalars().all()
        return SubjectProfileRow(
            subject_id=int(row["subject_id"]),
            source=SubjectProfileSource(
                title=str(row["title"] or ""),
                summary=str(row["summary"] or ""),
                aliases=split_values(row["aliases"]),
                meta_tags=split_values(row["meta_tags"]),
                trusted_tags=tuple(str(name) for name in trusted),
                credits=split_values(row["credits"]),
                relations=split_values(row["relations"]),
            ),
            meta=SubjectIndexMeta(
                year=_optional_int(row["year"]),
                quarter=_optional_int(row["quarter"]),
                score=_optional_float(row["score"]),
                rating_total=_optional_int(row["rating_total"]),
                collection_total=_optional_int(row["collection_total"]),
                air_status=str(row["air_status"] or "unknown"),
                type=int(row["type"]),
                nsfw=bool(row["nsfw"]),
            ),
        )
