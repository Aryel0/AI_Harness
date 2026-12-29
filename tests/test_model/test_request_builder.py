import unittest

from src.config.settings import Settings
from src.model.request_builder import (
    huggingface_builder,
    ollama_builder,
    openai_builder,
)
from src.schemas.messages import Message, MessageType, ToolCall
from src.schemas.tool import ToolDefinition


class RequestBuilderTests(unittest.TestCase):
    def setUp(self):
        self.tool = ToolDefinition(
            name="search",
            description="Search items",
            input_schema={"type": "object", "properties": {"query": {"type": "string"}}},
        )
        self.assistant = Message(
            type=MessageType.AGENT,
            content=None,
            tool_call=[
                ToolCall(
                    tool_id="call-1",
                    tool_name="search",
                    tool_input={"query": "example"},
                )
            ],
        )
        self.tool_result = Message(
            type=MessageType.TOOL,
            content="found",
            tool_call_id="call-1",
        )

    def test_openai_builder_serializes_arguments_and_maps_tool_result(self):
        settings = Settings(OPENAI_API_KEY="test-key")

        payload = openai_builder(
            [self.assistant, self.tool_result],
            [self.tool],
            settings,
        )

        self.assertEqual(payload["model"], settings.model)
        self.assertEqual(payload["messages"][0]["role"], "assistant")
        self.assertEqual(
            payload["messages"][0]["tool_calls"][0]["function"]["arguments"],
            '{"query": "example"}',
        )
        self.assertEqual(payload["messages"][1]["tool_call_id"], "call-1")
        self.assertEqual(payload["tools"][0]["function"]["name"], "search")

    def test_huggingface_builder_uses_openai_compatible_payload(self):
        settings = Settings(
            provider="huggingface",
            base_url="http://localhost:8000/v1",
        )

        payload = huggingface_builder([self.assistant], [self.tool], settings)

        self.assertEqual(payload["model"], settings.model)
        self.assertIsInstance(payload, dict)
        self.assertEqual(
            payload["messages"][0]["tool_calls"][0]["function"]["arguments"],
            '{"query": "example"}',
        )

    def test_ollama_builder_uses_native_dictionary_arguments(self):
        settings = Settings(provider="ollama", model="qwen2.5")

        payload = ollama_builder([self.assistant], [self.tool], settings)

        self.assertEqual(payload["model"], "qwen2.5")
        self.assertEqual(
            payload["messages"][0]["tool_calls"][0]["function"]["arguments"],
            {"query": "example"},
        )
        self.assertEqual(payload["options"]["num_predict"], settings.max_tokens)
