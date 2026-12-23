"""Shared access to the OpenAI API for all AI adapters."""

from __future__ import annotations

from functools import lru_cache
from typing import TypeVar

from openai import AsyncOpenAI, OpenAIError
from pydantic import BaseModel, ValidationError

SchemaT = TypeVar("SchemaT", bound=BaseModel)


class AiRequestError(RuntimeError):
    """The AI provider returned no usable result."""


@lru_cache(maxsize=1)
def get_openai_client(api_key: str) -> AsyncOpenAI:
    return AsyncOpenAI(api_key=api_key, max_retries=1)


class OpenAiStructuredClient:
    """Requests schema-conforming answers via the Responses API."""

    def __init__(
        self, *, client: AsyncOpenAI, model: str, timeout_seconds: float
    ) -> None:
        self._client = client
        self._model = model
        self._timeout_seconds = timeout_seconds

    async def parse(
        self, *, instructions: str, prompt: str, schema: type[SchemaT]
    ) -> SchemaT:
        # No sampling or reasoning parameters: support differs between models.
        try:
            response = await self._client.responses.parse(
                model=self._model,
                instructions=instructions,
                input=prompt,
                text_format=schema,
                store=False,
                timeout=self._timeout_seconds,
            )
        except (OpenAIError, ValidationError) as exc:
            raise AiRequestError(type(exc).__name__) from exc

        if response.output_parsed is None:
            raise AiRequestError("Response was refused or incomplete")
        return response.output_parsed
