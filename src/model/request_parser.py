import json
import logging
from collections.abc import Mapping
from typing import Any

from src.schemas.messages import ToolCall
from src.schemas.response import ModelResponse, Usage


logger = logging.getLogger(__name__)


def _as_mapping(raw_response: Any) -> dict[str, Any]:
    if isinstance(raw_response, str):
        raw_response = json.loads(raw_response)
    if isinstance(raw_response, Mapping):
        return dict(raw_response)
    model_dump = getattr(raw_response, "model_dump", None)
    if callable(model_dump):
        return model_dump(mode="json")
    raise TypeError("Provider response must be a mapping or SDK response object.")


def _get(value: Any, key: str, default: Any = None) -> Any:
    if isinstance(value, Mapping):
        return value.get(key, default)
    return getattr(value, key, default)


def _parse_tool_arguments(arguments: Any) -> dict[str, Any]:
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError:
            logger.warning("Model returned malformed JSON for tool arguments.")
            return {}
    if not isinstance(arguments, dict):
        logger.warning("Model returned non-object JSON for tool arguments.")
        return {}
    return arguments


def _parse_openai_compatible_response(
    raw_response: Any,
    *,
    provider: str,
    model: str | None,
) -> ModelResponse:
    raw = _as_mapping(raw_response)
    choice = raw["choices"][0]
    message = _get(choice, "message")
    tool_calls = []
    for raw_tool_call in _get(message, "tool_calls", []) or []:
        function = _get(raw_tool_call, "function", {})
        tool_calls.append(
            ToolCall(
                tool_id=_get(raw_tool_call, "id"),
                tool_name=_get(function, "name"),
                tool_input=_parse_tool_arguments(_get(function, "arguments", {})),
            )
        )

    finish_reason = _get(choice, "finish_reason")
    if finish_reason not in {"stop", "tool_calls", "length"}:
        finish_reason = "unknown"
    raw_usage = _get(raw, "usage")
    usage = None
    if raw_usage is not None:
        prompt_tokens = _get(raw_usage, "prompt_tokens", 0)
        completion_tokens = _get(raw_usage, "completion_tokens", 0)
        usage = Usage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=_get(
                raw_usage,
                "total_tokens",
                prompt_tokens + completion_tokens,
            ),
        )

    return ModelResponse(
        content=_get(message, "content"),
        tool_calls=tool_calls,
        finish_reason=finish_reason,
        usage=usage,
        raw_response=raw,
        model_name=_get(raw, "model") or model or "unknown",
        provided_by=provider,
    )


def parse_openai_response(
    raw_response: Any,
    *,
    provider: str = "openai",
    model: str | None = None,
) -> ModelResponse:
    return _parse_openai_compatible_response(
        raw_response,
        provider=provider,
        model=model,
    )


def parse_huggingface_response(
    raw_response: Any,
    *,
    model: str | None = None,
) -> ModelResponse:
    return _parse_openai_compatible_response(
        raw_response,
        provider="huggingface",
        model=model,
    )


def parse_ollama_response(
    raw_response: Any,
    *,
    model: str | None = None,
) -> ModelResponse:
    raw = _as_mapping(raw_response)
    message = _get(raw, "message", {})
    tool_calls = [
        ToolCall(
            tool_id=_get(tool_call, "id"),
            tool_name=_get(_get(tool_call, "function", {}), "name"),
            tool_input=_parse_tool_arguments(
                _get(_get(tool_call, "function", {}), "arguments", {})
            ),
        )
        for tool_call in (_get(message, "tool_calls", []) or [])
    ]

    prompt_tokens = _get(raw, "prompt_eval_count", 0)
    completion_tokens = _get(raw, "eval_count", 0)
    done_reason = _get(raw, "done_reason")
    if tool_calls:
        finish_reason = "tool_calls"
    elif done_reason in {"stop", "length"}:
        finish_reason = done_reason
    else:
        finish_reason = "unknown"

    return ModelResponse(
        content=_get(message, "content"),
        tool_calls=tool_calls,
        finish_reason=finish_reason,
        usage=Usage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
        ),
        raw_response=raw,
        model_name=_get(raw, "model") or model or "unknown",
        provided_by="ollama",
    )
