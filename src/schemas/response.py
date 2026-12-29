from pydantic import BaseModel, Field
from typing import List, Any
from .messages import ToolCall


class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

    model_config = {"extra": "forbid"}


class ModelResponse(BaseModel):
    content: str | None
    tool_calls: List[ToolCall] = Field(default_factory=list)
    finish_reason: str | None = None
    usage: Usage | None = None
    raw_response: dict[str, Any] | None = None
    model_name: str 
    provided_by: str

    @property
    def is_tool_call(self) -> bool:
        return len(self.tool_calls) > 0

    model_config = {"extra": "forbid"}