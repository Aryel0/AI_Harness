import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from src.config.settings import Settings
from src.model.adapter import HuggingFaceAdapter, OllamaAdapter, OpenAIAdapter
from src.schemas.messages import Message, MessageType


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.messages = [Message(type=MessageType.USER, content="Hi")]
        self.response = {
            "model": "test-model",
            "choices": [
                {
                    "finish_reason": "stop",
                    "message": {"content": "Hello", "tool_calls": []},
                }
            ],
        }

    def make_openai_client(self):
        client = MagicMock()
        client.chat.completions.create = AsyncMock(return_value=self.response)
        return client

    def test_openai_adapter_uses_mocked_sdk_and_returns_normalized_response(self):
        settings = Settings(OPENAI_API_KEY="test-key", model="test-model")
        client = self.make_openai_client()

        with patch("src.model.adapter.AsyncOpenAI", return_value=client) as sdk:
            adapter = OpenAIAdapter(settings)
            result = asyncio.run(adapter.complete(self.messages, []))

        sdk.assert_called_once_with(
            api_key="test-key",
            base_url=None,
            timeout=settings.request_timeout,
            max_retries=settings.max_retries,
        )
        self.assertEqual(client.chat.completions.create.await_args.kwargs["model"], "test-model")
        self.assertEqual(result.content, "Hello")

    def test_huggingface_adapter_uses_optional_token_and_endpoint(self):
        settings = Settings(
            provider="huggingface",
            model="local-model",
            base_url="http://localhost:8000/v1",
        )
        client = self.make_openai_client()

        with patch("src.model.adapter.AsyncOpenAI", return_value=client) as sdk:
            adapter = HuggingFaceAdapter(settings)
            result = asyncio.run(adapter.complete(self.messages, []))

        sdk.assert_called_once_with(
            api_key="local-endpoint",
            base_url="http://localhost:8000/v1",
            timeout=settings.request_timeout,
            max_retries=settings.max_retries,
        )
        self.assertEqual(result.provided_by, "huggingface")

    def test_ollama_adapter_uses_mocked_native_async_client(self):
        settings = Settings(provider="ollama", model="qwen2.5")
        client = MagicMock()
        client.chat = AsyncMock(
            return_value={
                "model": "qwen2.5",
                "message": {"content": "Hello", "tool_calls": []},
                "prompt_eval_count": 2,
                "eval_count": 3,
                "done_reason": "stop",
            }
        )

        with patch("src.model.adapter.AsyncClient", return_value=client) as sdk:
            adapter = OllamaAdapter(settings)
            result = asyncio.run(adapter.complete(self.messages, []))

        sdk.assert_called_once_with(
            host="http://localhost:11434",
            timeout=settings.request_timeout,
        )
        self.assertEqual(client.chat.await_args.kwargs["model"], "qwen2.5")
        self.assertEqual(result.content, "Hello")
        self.assertEqual(result.provided_by, "ollama")
