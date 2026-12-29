from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field


class ToolDefinition(BaseModel):
    name: str
    description: str
    input_schema: dict[str, Any]

    model_config = {"extra": "forbid"}


class ToolResult(BaseModel):
    tool_call_id: str
    success: bool
    output: Any = None
    error: str | None = None
    duration: float| None = None

    model_config = {"extra": "forbid"}


class ToolContext(BaseModel):
    session_id: str
    task_id: str
    run_id: str
    metadata: dict[str, Any] = Field(default_factory=dict)


@runtime_checkable
class Tool(Protocol):
    name: str
    description: str
    input_schema: dict[str, Any]

    async def execute(
        self,
        input: dict[str, Any],
        context: ToolContext,
    ) -> ToolResult: ...

   