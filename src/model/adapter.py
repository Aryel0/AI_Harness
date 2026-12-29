from typing import Any

from openai import AsyncOpenAI
from ollama import AsyncClient
import tiktoken

from src.config.settings import Settings
from src.model.request_builder import (
    huggingface_builder,
    ollama_builder,
    openai_builder,
)
from src.model.request_parser import (
    parse_huggingface_response,
    parse_ollama_response,
    parse_openai_response,
)
from src.schemas.messages import Message
from src.schemas.response import ModelResponse
from src.schemas.tool import ToolDefinition


class OpenAIAdapter:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=settings.request_timeout,
            max_retries=settings.max_retries,
        )

    async def complete(
        self,
        messages: list[Message],
        tools: list[ToolDefinition],
        **kwargs: Any,
    ) -> ModelResponse:
        payload = openai_builder(messages, tools, self.settings)
        payload.update(kwargs)
        raw_response = await self.client.chat.completions.create(**payload)

        return parse_openai_response(
            raw_response,
            provider=self.settings.provider,
            model=self.settings.model,
        )

    def count_tokens(self, messages: list[Message], **kwargs: Any) -> int:
        """Estimate tokens with tiktoken; unknown model names use cl100k_base."""
        model = kwargs.get("model", self.settings.model)
        try:
            encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            encoding = tiktoken.get_encoding("cl100k_base")

        token_count = 0
        for message in messages:
            token_count += len(encoding.encode(message.type.value, disallowed_special=()))
            token_count += len(encoding.encode(message.content or "", disallowed_special=()))
            token_count += len(encoding.encode(message.tool_call_id or "", disallowed_special=()))
            for tool_call in message.tool_call:
                token_count += len(encoding.encode(tool_call.tool_name, disallowed_special=()))
                token_count += len(
                    encoding.encode(
                        str(tool_call.tool_input),
                        disallowed_special=(),
                    )
                )

        return token_count


class HuggingFaceAdapter:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = AsyncOpenAI(
            api_key=settings.hf_token or "local-endpoint",
            base_url=settings.base_url,
            timeout=settings.request_timeout,
            max_retries=settings.max_retries,
        )

    async def complete(
        self,
        messages: list[Message],
        tools: list[ToolDefinition],
        **kwargs: Any,
    ) -> ModelResponse:
        payload = huggingface_builder(messages, tools, self.settings)
        payload.update(kwargs)
        raw_response = await self.client.chat.completions.create(**payload)

        return parse_huggingface_response(raw_response, model=self.settings.model)

    def count_tokens(self, messages: list[Message], **kwargs: Any) -> int:
        model = kwargs.get("model", self.settings.model)
        try:
            encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            encoding = tiktoken.get_encoding("cl100k_base")

        return sum(
            len(encoding.encode(text, disallowed_special=()))
            for message in messages
            for text in (
                message.type.value,
                message.content or "",
                message.tool_call_id or "",
                *(call.tool_name for call in message.tool_call),
                *(str(call.tool_input) for call in message.tool_call),
            )
        )


class OllamaAdapter:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = AsyncClient(
            host=settings.base_url or "http://localhost:11434",
            timeout=settings.request_timeout,
        )

    async def complete(
        self,
        messages: list[Message],
        tools: list[ToolDefinition],
        **kwargs: Any,
    ) -> ModelResponse:
        payload = ollama_builder(messages, tools, self.settings)
        payload.update(kwargs)
        raw_response = await self.client.chat(**payload)

        return parse_ollama_response(raw_response, model=self.settings.model)

    def count_tokens(self, messages: list[Message], **kwargs: Any) -> int:
        model = kwargs.get("model", self.settings.model)
        try:
            encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            encoding = tiktoken.get_encoding("cl100k_base")

        return sum(
            len(encoding.encode(text, disallowed_special=()))
            for message in messages
            for text in (
                message.type.value,
                message.content or "",
                message.tool_call_id or "",
                *(call.tool_name for call in message.tool_call),
                *(str(call.tool_input) for call in message.tool_call),
            )
        )
