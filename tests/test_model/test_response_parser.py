import unittest
from unittest.mock import patch

from src.model.request_parser import (
    parse_huggingface_response,
    parse_ollama_response,
    parse_openai_response,
)


class ResponseParserTests(unittest.TestCase):
    def test_openai_text_response_normalizes_content_usage_and_reason(self):
        raw = {
            "model": "gpt-4o-mini",
            "choices": [
                {
                    "finish_reason": "stop",
                    "message": {"content": "Hello", "tool_calls": []},
                }
            ],
            "usage": {
                "prompt_tokens": 4,
                "completion_tokens": 2,
                "total_tokens": 6,
            },
        }

        response = parse_openai_response(raw, model="configured-model")

        self.assertEqual(response.content, "Hello")
        self.assertEqual(response.finish_reason, "stop")
        self.assertEqual(response.usage.total_tokens, 6)
        self.assertEqual(response.model_name, "gpt-4o-mini")
        self.assertEqual(response.provided_by, "openai")
        self.assertEqual(response.raw_response, raw)

    def test_huggingface_tool_response_parses_json_arguments(self):
        raw = {
            "model": "local-model",
            "choices": [
                {
                    "finish_reason": "tool_calls",
                    "message": {
                        "content": None,
                        "tool_calls": [
                            {
                                "id": "call-1",
                                "function": {
                                    "name": "search",
                                    "arguments": '{"query":"example"}',
                                },
                            }
                        ],
                    },
                }
            ],
        }

        response = parse_huggingface_response(raw, model="configured-model")

        self.assertIsNone(response.content)
        self.assertEqual(response.tool_calls[0].tool_input, {"query": "example"})
        self.assertEqual(response.provided_by, "huggingface")
        self.assertEqual(response.model_name, "local-model")

    def test_malformed_tool_arguments_are_logged_and_empty(self):
        raw = {
            "choices": [
                {
                    "finish_reason": "tool_calls",
                    "message": {
                        "content": None,
                        "tool_calls": [
                            {
                                "id": "call-1",
                                "function": {"name": "search", "arguments": "{"},
                            }
                        ],
                    },
                }
            ]
        }

        with patch("src.model.request_parser.logger.warning") as warning:
            response = parse_openai_response(raw)

        self.assertEqual(response.tool_calls[0].tool_input, {})
        warning.assert_called_once()

    def test_ollama_response_uses_native_usage_and_tool_shape(self):
        raw = {
            "model": "qwen2.5",
            "message": {
                "content": None,
                "tool_calls": [
                    {
                        "function": {
                            "name": "search",
                            "arguments": {"query": "example"},
                        }
                    }
                ],
            },
            "prompt_eval_count": 8,
            "eval_count": 3,
            "done_reason": "stop",
        }

        response = parse_ollama_response(raw)

        self.assertEqual(response.tool_calls[0].tool_input, {"query": "example"})
        self.assertEqual(response.usage.total_tokens, 11)
        self.assertEqual(response.finish_reason, "tool_calls")
        self.assertEqual(response.provided_by, "ollama")
