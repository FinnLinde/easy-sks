from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from exam.model.exam_result import ExamEvaluation


@dataclass(frozen=True)
class ExamEvaluationRequest:
    """Inputs needed to evaluate one answer against a reference."""

    question_text: str
    short_answer: list[str]
    reference_answer: str
    student_answer: str
    max_score: float
    score_step: float = 1.0


class ExamEvaluatorPort(Protocol):
    """Port for evaluating exam answers."""

    async def evaluate(self, request: ExamEvaluationRequest) -> ExamEvaluation:
        ...
