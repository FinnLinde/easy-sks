import asyncio

import pytest

from card.model.card import Card
from card.model.card_content import CardContent
from common.errors import DomainError, NotFoundError
from exam.model.exam_result import ExamEvaluation
from exam.service.exam_service import MAX_PARALLEL_EVALUATIONS, ExamService


class InMemoryExamRepository:
    def __init__(self) -> None:
        self.sessions = {}
        self.answers = {}

    async def create_session(self, session, answers):
        self.sessions[session.id] = session
        self.answers[session.id] = answers

    async def get_session(self, session_id):
        return self.sessions.get(session_id)

    async def save_session(self, session):
        self.sessions[session.id] = session

    async def list_answers(self, session_id):
        return self.answers[session_id]

    async def get_answer(self, session_id, card_id):
        return next((a for a in self.answers[session_id] if a.card_id == card_id), None)

    async def save_answer(self, answer):
        pass


class InMemoryCardRepository:
    def __init__(self, cards) -> None:
        self.cards = cards

    async def list_all(self):
        return self.cards

    async def get_by_ids(self, card_ids):
        return [card for card in self.cards if card.card_id in card_ids]


class RecordingEvaluator:
    def __init__(self) -> None:
        self.running = 0
        self.peak = 0
        self.requests = []

    async def evaluate(self, request):
        self.requests.append(request)
        self.running += 1
        self.peak = max(self.peak, self.running)
        await asyncio.sleep(0)
        self.running -= 1
        points = float(request.student_answer or 0)
        return ExamEvaluation(score=points, is_correct=points == 2, feedback="ok")


@pytest.fixture
def evaluator() -> RecordingEvaluator:
    return RecordingEvaluator()


@pytest.fixture
def service(evaluator) -> ExamService:
    cards = [
        Card(
            card_id=f"card_{i:02}",
            front=CardContent(text=f"[image: sks_images/{i}.gif] Frage {i}"),
            answer=CardContent(text=f"[image: sks_images/{i}.gif] Antwort {i}"),
            exam_sheets=[1],
        )
        for i in range(30)
    ]
    return ExamService(InMemoryExamRepository(), InMemoryCardRepository(cards), evaluator)


@pytest.mark.asyncio
async def test_parallel_grading_keeps_scores_with_their_questions(service, evaluator):
    details = await service.start_session(sheet_number=1)
    session_id = details.session.id
    for i, question in enumerate(details.questions):
        await service.save_answer(session_id, question.card.card_id, str(i % 3))

    result = await service.submit_session(session_id)

    assert [q.score for q in result.questions] == [float(i % 3) for i in range(30)]
    assert result.questions[7].reference_answer == "[image: sks_images/7.gif] Antwort 7"
    assert result.total_score == 30.0
    assert not result.passed
    assert 1 < evaluator.peak <= MAX_PARALLEL_EVALUATIONS
    assert evaluator.requests[0].question_text == "Frage 0"


@pytest.mark.asyncio
async def test_unknown_session_and_locked_session_raise_domain_errors(service):
    with pytest.raises(NotFoundError):
        await service.get_result("missing")

    details = await service.start_session(sheet_number=1)
    await service.submit_session(details.session.id)
    with pytest.raises(DomainError, match="not editable"):
        await service.save_answer(details.session.id, "card_00", "2")
