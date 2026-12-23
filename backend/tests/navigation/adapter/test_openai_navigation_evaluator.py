import httpx
import pytest

from ai.openai_client import OpenAiStructuredClient
from navigation.adapter.heuristic_navigation_evaluator import HeuristicNavigationEvaluator
from navigation.adapter.openai_navigation_evaluator import OpenAiNavigationEvaluator
from navigation.service.navigation_evaluator_port import NavigationEvaluationRequest
from tests.ai.fake_openai import openai_client, structured_response

_REQUEST = NavigationEvaluationRequest(
    context="Kontext",
    sub_questions=["Kurs?"],
    key_answers=["KaK = 286° [± 1°]"],
    solution_text="KaK = 286°",
    student_answer="286",
    max_score=2.0,
)


def _evaluator(handler) -> OpenAiNavigationEvaluator:
    llm = OpenAiStructuredClient(
        client=openai_client(handler), model="test-model", timeout_seconds=1
    )
    return OpenAiNavigationEvaluator(llm, fallback=HeuristicNavigationEvaluator())


@pytest.mark.asyncio
async def test_score_is_rounded_to_half_points():
    evaluator = _evaluator(lambda _: structured_response({"score": 1.4, "feedback": "ok"}))
    result = await evaluator.evaluate(_REQUEST)
    assert (result.score, result.is_correct) == (1.5, True)


@pytest.mark.asyncio
async def test_provider_error_falls_back_to_heuristic():
    evaluator = _evaluator(lambda _: httpx.Response(500, json={}))
    result = await evaluator.evaluate(_REQUEST)
    assert result.score == 2.0
    assert "KI-Bewertung war nicht verfügbar" in result.feedback
