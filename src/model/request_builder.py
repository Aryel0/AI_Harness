import json
from typing import Any

from src.config.settings import Settings
from src.schemas.messages import Message, MessageType
from src.schemas.tool import ToolDefinition


def _build_openai_compatible_payload(
    messages: list[Message],
    tools: list[ToolDefinition],
    settings: Settings,
) -> dict[str, Any]:
    message_dicts = []
    for message in messages:
        message_dict: dict[str, Any] = {
            "role": message.type.value,
            "content": message.content,
        }
        if message.tool_call:
            message_dict["tool_calls"] = [
                {
                    **({"id": call.tool_id} if call.tool_id is not None else {}),
                    "type": "function",
                    "function": {
                        "name": call.tool_name,
                        "arguments": json.dumps(call.tool_input),
                    },
                }
                for call in message.tool_call
            ]
        if message.type == MessageType.TOOL and message.tool_call_id is not None:
            message_dict["tool_call_id"] = message.tool_call_id
        message_dicts.append(message_dict)

    return {
        "model": settings.model,
        "messages": message_dicts,
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema,
                },
            }
            for tool in tools
        ],
        "max_tokens": settings.max_tokens,
    }


def openai_builder(
    messages: list[Message],
    tools: list[ToolDefinition],
    settings: Settings,
) -> dict[str, Any]:
    return _build_openai_compatible_payload(messages, tools, settings)


def huggingface_builder(
    messages: list[Message],
    tools: list[ToolDefinition],
    settings: Settings,
) -> dict[str, Any]:
    return _build_openai_compatible_payload(messages, tools, settings)


def ollama_builder(
    messages: list[Message],
    tools: list[ToolDefinition],
    settings: Settings,
) -> dict[str, Any]:
    message_dicts = []
    for message in messages:
        message_dict: dict[str, Any] = {
            "role": message.type.value,
            "content": message.content or "",
        }
        if message.tool_call:
            message_dict["tool_calls"] = [
                {
                    "function": {
                        "name": call.tool_name,
                        "arguments": call.tool_input,
                    },
                }
                for call in message.tool_call
            ]
        message_dicts.append(message_dict)

    return {
        "model": settings.model,
        "messages": message_dicts,
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema,
                },
            }
            for tool in tools
        ],
        "options": {"num_predict": settings.max_tokens},
    }
