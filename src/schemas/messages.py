import json
from pydantic import BaseModel, Field
from pydantic import field_validator
from datetime import datetime, timezone
from typing import Any, List, Optional
from enum import Enum

class MessageType(str, Enum):
    SYSTEM = "system"
    USER = "user"
    TOOL = "tool"
    AGENT = "assistant"

class ToolCall(BaseModel):
    tool_id: Optional[str] = None
    tool_name: str
    tool_input: dict[str, Any]
    tool_output: Optional[str] = None

    @field_validator("tool_input", mode="before")
    @classmethod
    def parse_json_tool_input(cls, value: Any) -> Any:
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError as exc:
                raise ValueError("tool_input must contain a JSON object") from exc
        return value
    


class Message(BaseModel):
    type: MessageType
    content: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    tool_call: List[ToolCall] = Field(default_factory=list)
    tool_call_id: Optional[str] = None

    model_config = {"extra": "forbid"}




