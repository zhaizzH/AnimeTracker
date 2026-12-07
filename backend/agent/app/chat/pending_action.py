
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

class _AliasCompatModel(BaseModel):

    model_config = ConfigDict(populate_by_name=True)

class CollectionProgressPendingItem(_AliasCompatModel):
    subject_id: int = Field(alias="subjectId")
    subject_name: str = Field(alias="subjectName")
    current_ep_status: int | None = Field(alias="currentEpStatus")
    target_ep_status: int | None = Field(alias="targetEpStatus")

class CollectionProgressPendingAction(_AliasCompatModel):
    type: Literal["COLLECTION_PROGRESS_UPDATE"]
    preview_id: str
    user_id: int
    expires_at: datetime
    items: list[CollectionProgressPendingItem] = Field(default_factory=list, alias="summary")

class WishlistPendingItem(_AliasCompatModel):
    subject_id: int = Field(alias="subjectId")
    subject_name: str = Field(alias="subjectName")

class WishlistPendingAction(_AliasCompatModel):
    type: Literal["ADD_TO_WISHLIST"]
    user_id: int
    expires_at: datetime
    items: list[WishlistPendingItem] = Field(default_factory=list)
    action_id: str = Field(default="", alias="actionId")

class SubjectResolutionCandidate(_AliasCompatModel):

    subject_id: int = Field(alias="subjectId")
    subject_name: str = Field(alias="subjectName")
    match_source: str = Field(alias="matchSource")
    match_type: str = Field(alias="matchType")

class SubjectResolutionPendingAction(_AliasCompatModel):

    type: Literal["SUBJECT_RESOLUTION"]
    user_id: int
    expires_at: datetime
    query: str = ""
    collection_type: int | None = Field(default=None, alias="collectionType")
    candidates: list[SubjectResolutionCandidate] = Field(default_factory=list)

class SetCollectionTypePendingAction(_AliasCompatModel):

    type: Literal["SET_COLLECTION_TYPE"]
    user_id: int
    expires_at: datetime
    subject_id: int = Field(alias="subjectId")
    subject_name: str = Field(alias="subjectName")
    target_type: int = Field(alias="targetType")
    current_type: int | None = Field(default=None, alias="currentType")
    action: Literal["ADD", "CHANGE"] = "ADD"
    action_id: str = Field(default="", alias="actionId")

PendingAction = Annotated[
    CollectionProgressPendingAction
    | WishlistPendingAction
    | SubjectResolutionPendingAction
    | SetCollectionTypePendingAction,
    Field(discriminator="type"),
]

_adapter = TypeAdapter(PendingAction)

def parse_pending_action_json(raw: str | bytes) -> PendingAction:
    return _adapter.validate_json(raw)
