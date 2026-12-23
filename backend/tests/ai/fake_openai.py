"""Runs the real OpenAI SDK against an in-memory transport."""

from __future__ import annotations

import json
from collections.abc import Callable

import httpx
from openai import AsyncOpenAI


def openai_client(handler: Callable[[httpx.Request], httpx.Response]) -> AsyncOpenAI:
    return AsyncOpenAI(
        api_key="test-key",
        max_retries=0,
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )


def structured_response(payload: dict) -> httpx.Response:
    return _response({"type": "output_text", "text": json.dumps(payload), "annotations": []})


def refusal_response() -> httpx.Response:
    return _response({"type": "refusal", "refusal": "no"})


def _response(content: dict) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "id": "resp_1",
            "object": "response",
            "created_at": 0,
            "status": "completed",
            "model": "test-model",
            "output": [
                {
                    "id": "msg_1",
                    "type": "message",
                    "role": "assistant",
                    "status": "completed",
                    "content": [content],
                }
            ],
            "parallel_tool_calls": True,
            "tool_choice": "auto",
            "tools": [],
        },
    )
