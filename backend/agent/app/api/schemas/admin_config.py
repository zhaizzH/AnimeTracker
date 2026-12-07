from enum import Enum

from pydantic import BaseModel, Field

class PromptOut(BaseModel):
    promptKey: str
    promptContent: str

class PromptUpdateRequest(BaseModel):
    promptContent: str

class ModelConfig(BaseModel):
    model: str | None = None
    modelRoute: str | None = None
    temperature: float | None = None
    maxTokens: int | None = None
    reasoningEffort: str | None = None

class FieldSource(str, Enum):

    default = "default"
    override = "override"

class ModelConfigSources(BaseModel):
    model: FieldSource
    modelRoute: FieldSource
    temperature: FieldSource
    maxTokens: FieldSource
    reasoningEffort: FieldSource

class ModelConfigView(ModelConfig):

    sources: ModelConfigSources = Field(alias="_sources")
