import json

import httpx
import pytest

from ai.openai_client import OpenAiStructuredClient
from exam.adapter.heuristic_exam_evaluator import HeuristicExamEvaluator
from exam.adapter.openai_exam_evaluator import OpenAiExamEvaluator
from exam.service.exam_evaluator_port import ExamEvaluationRequest
from tests.ai.fake_openai import openai_client, refusal_response, structured_response


def _evaluator(handler) -> OpenAiExamEvaluator:
    llm = OpenAiStructuredClient(
        client=openai_client(handler), model="test-model", timeout_seconds=1
    )
    return OpenAiExamEvaluator(llm, fallback=HeuristicExamEvaluator())


def _request(answer: str, **overrides) -> ExamEvaluationRequest:
    return ExamEvaluationRequest(
        **{
            "question_text": "Frage",
            "short_answer": ["Seekarten berichtigen"],
            "reference_answer": "Seekarten berichtigen",
            "student_answer": answer,
            "max_score": 2.0,
            **overrides,
        }
    )


@pytest.mark.asyncio
async def test_sends_structured_unstored_request_without_sampling_parameters():
    sent = {}

    def handler(request: httpx.Request) -> httpx.Response:
        sent["path"] = request.url.path
        sent["body"] = json.loads(request.content)
        return structured_response({"score": 2, "feedback": "Gut", "errors": []})

    result = await _evaluator(handler).evaluate(_request("Seekarten berichtigen"))

    assert result.score == 2.0
    assert result.is_correct
    assert sent["path"].endswith("/responses")
    assert sent["body"]["store"] is False
    assert sent["body"]["text"]["format"]["type"] == "json_schema"
    assert not {"temperature", "top_p", "reasoning"} & sent["body"].keys()


@pytest.mark.asyncio
async def test_score_is_clamped_and_determines_correctness():
    evaluator = _evaluator(
        lambda _: structured_response({"score": 99, "feedback": "", "errors": [" "]})
    )
    result = await evaluator.evaluate(_request("x"))
    assert (result.score, result.is_correct, result.errors) == (2.0, True, [])


@pytest.mark.asyncio
async def test_half_points_survive_with_fine_score_step():
    evaluator = _evaluator(
        lambda _: structured_response({"score": 0.5, "feedback": "Teils", "errors": []})
    )
    result = await evaluator.evaluate(_request("x", max_score=1.0, score_step=0.5))
    assert result.score == 0.5


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "handler",
    [
        lambda _: httpx.Response(401, json={"error": {"message": "bad key sk-secret"}}),
        lambda _: refusal_response(),
        lambda _: structured_response({"unexpected": True}),
    ],
    ids=["auth-error", "refusal", "schema-mismatch"],
)
async def test_provider_problems_fall_back_to_heuristic(handler, caplog):
    result = await _evaluator(handler).evaluate(_request("Seekarten berichtigen"))
    assert result.score == 2.0
    assert "KI-Bewertung war nicht verfügbar" in result.feedback
    assert "AI exam grading failed" in caplog.text
    assert "sk-secret" not in caplog.text
