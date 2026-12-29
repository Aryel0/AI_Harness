from src.schemas.messages import Message
from src.schemas.tool import ToolDefinition
from src.schemas.response import ModelResponse
from typing import Any, Protocol, runtime_checkable

#Every provider should look like this

@runtime_checkable
class ModelProvider(Protocol):
    async def complete(self, messages: list[Message],
                       tools: list[ToolDefinition],
                       **kwargs: Any) -> ModelResponse:

        """Generate a response from the model given a list of messages and tools."""

        ...


    def count_tokens(self, messages: list[Message], **kwargs: Any) -> int:
        """Count the number of tokens in a list of messages."""

        ...

