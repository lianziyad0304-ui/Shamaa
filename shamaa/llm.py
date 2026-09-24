"""Thin LLM layer: one method, `complete_json`, that returns a validated Pydantic model.

Real calls go through OpenRouter (OpenAI-compatible API). Tests inject `FakeLLM`.
The app never depends on the model honouring `response_format` — output is
parsed tolerantly and validated, with one retry, before anything reaches a page.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any, Callable, TypeVar

import openai
from openai import OpenAI
from pydantic import BaseModel, ValidationError

from . import config

log = logging.getLogger("shamaa.llm")

T = TypeVar("T", bound=BaseModel)

_FENCE_RE = re.compile(r"^```[a-zA-Z]*\s*|\s*```$", re.MULTILINE)


class LLMError(Exception):
    """Raised when no valid structured reply could be obtained."""


def extract_json(text: str) -> dict[str, Any]:
    """Pull the first JSON object out of a model reply, tolerating fences and chatter."""
    cleaned = _FENCE_RE.sub("", text.strip())
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise LLMError("no JSON object in reply")
    return json.loads(cleaned[start : end + 1])


def _schema_for(model_cls: type[BaseModel]) -> dict[str, Any]:
    schema = model_cls.model_json_schema()
    schema["additionalProperties"] = False
    return schema


class OpenRouterLLM:
    def __init__(self, api_key: str, model: str | None = None, *,
                 base_url: str = config.OPENROUTER_BASE_URL, timeout: float = 90.0):
        self.model = model or config.model()
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=1,
            default_headers={"X-Title": "Shamaa"},
        )

    def complete_json(self, system: str, messages: list[dict], schema: type[T], *,
                      max_tokens: int = 4096, reasoning_effort: str = "low") -> T:
        convo = [{"role": "system", "content": system}, *messages]
        nudge = {
            "role": "user",
            "content": "Reply with ONLY a valid JSON object matching the schema. No prose, no code fences.",
        }
        last_error: Exception | None = None
        for attempt in range(2):
            try:
                text = self._call(convo if attempt == 0 else [*convo, nudge],
                                  schema, max_tokens, reasoning_effort)
                return schema.model_validate(extract_json(text))
            except (LLMError, ValidationError, json.JSONDecodeError) as exc:
                last_error = exc
                log.warning("structured reply invalid (attempt %d): %s", attempt + 1, exc)
            except openai.APIStatusError as exc:
                # 4xx other than 429 will not get better on retry.
                if exc.status_code != 429 and exc.status_code < 500:
                    raise LLMError(f"API error {exc.status_code}: {exc.message}") from exc
                last_error = exc
                log.warning("API status %s (attempt %d)", exc.status_code, attempt + 1)
            except (openai.APIConnectionError, openai.APITimeoutError) as exc:
                last_error = exc
                log.warning("network error (attempt %d): %s", attempt + 1, exc)
        raise LLMError(str(last_error))

    def _call(self, messages: list[dict], schema: type[BaseModel],
              max_tokens: int, reasoning_effort: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens,
            response_format={
                "type": "json_schema",
                "json_schema": {"name": schema.__name__, "strict": True, "schema": _schema_for(schema)},
            },
            extra_body={"reasoning": {"effort": reasoning_effort}},
        )
        choice = response.choices[0]
        text = choice.message.content or ""
        if not text.strip():
            raise LLMError(f"empty reply (finish_reason={choice.finish_reason})")
        return text


class FakeLLM:
    """Test double. `responder(system, messages, schema) -> dict | BaseModel | Exception`."""

    def __init__(self, responder: Callable[..., Any] | None = None):
        self.responder = responder
        self.calls: list[dict] = []

    def complete_json(self, system: str, messages: list[dict], schema: type[T], **kwargs) -> T:
        self.calls.append({"system": system, "messages": messages, "schema": schema, **kwargs})
        if self.responder is None:
            raise LLMError("FakeLLM has no responder")
        result = self.responder(system, messages, schema)
        if isinstance(result, Exception):
            raise result
        if isinstance(result, BaseModel):
            return result
        return schema.model_validate(result)


def build_llm() -> OpenRouterLLM | None:
    """Return a real client, or None when no key is configured (the app degrades gracefully)."""
    key = config.api_key()
    if not key:
        return None
    return OpenRouterLLM(api_key=key, model=config.model())
