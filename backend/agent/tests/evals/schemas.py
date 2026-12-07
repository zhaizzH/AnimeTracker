
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

class GoldenExpectation(BaseModel):

    model_config = ConfigDict(frozen=True)

    expected_subject_ids: list[int] = Field(default_factory=list)
    must_contain_all: list[int] = Field(default_factory=list)
    hard_filters: dict[str, Any] = Field(default_factory=dict)

class GoldenTrace(BaseModel):

    model_config = ConfigDict(frozen=True)

    snapshot_id: str = Field(min_length=1)
    captured_at: str = Field(min_length=1)
    evidence_id: str = Field(min_length=1)
    sql_template: str = Field(min_length=1)
    parameters: dict[str, Any] = Field(default_factory=dict)
    source_tables: list[str] = Field(default_factory=list)
    result_count: int = Field(ge=0)
    result_ids_hash: str = Field(min_length=64, max_length=64)
    index_version: str = Field(min_length=1)
    profile_version: str = Field(min_length=1)

class GoldenCase(BaseModel):

    model_config = ConfigDict(frozen=True)

    id: str
    category: Literal[
        "title_alias",
        "structured_filter",
        "subjective_semantic",
        "person_character",
        "series_relation",
        "negation",
        "degradation",
    ]
    description: str
    query: dict[str, Any]
    expectation: GoldenExpectation
    trace: GoldenTrace | None = None

class CaseResult(BaseModel):

    case_id: str
    category: str
    retrieved_ids: list[int]
    expected_ids: list[int]
    hit_ids: list[int]
    precision: float
    recall: float
    dcg: float
    ideal_dcg: float
    ndcg: float
    rr: float
    all_must_contain_hit: bool

class EvalReport(BaseModel):

    total_cases: int
    recall_at_k: float
    mrr_at_k: float
    ndcg_at_k: float
    hard_filter_accuracy: float
    per_category: dict[str, dict[str, float]]
    case_results: list[CaseResult]
