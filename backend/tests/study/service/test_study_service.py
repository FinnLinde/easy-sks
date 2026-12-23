from datetime import datetime, timedelta, timezone

import pytest

from card.model.card import Card
from common.errors import NotFoundError
from exam.model.exam_result import ExamEvaluation
from scheduling.model.card_scheduling_info import CardSchedulingInfo
from scheduling.model.rating import Rating
from scheduling.model.review_log import ReviewLog
from scheduling.service.scheduling_service import SchedulingService
from study.adapter.exam_evaluator_adapter import ExamBackedStudyAnswerEvaluator
from study.model.answer_evaluation import StudyAnswerVerdict
from study.model.sks_topic import SksTopic
from study.service.study_service import StudyService

NOW = datetime.now(timezone.utc)


class InMemoryCardRepository:
    def __init__(self, cards) -> None:
        self.cards = cards

    async def list_all(self):
        return self.cards

    async def get_by_id(self, card_id):
        return next((card for card in self.cards if card.card_id == card_id), None)

    async def get_by_tags(self, tags):
        return [card for card in self.cards if set(tags) & set(card.tags)]


class InMemorySchedulingRepository:
    def __init__(self, infos=(), logs=()) -> None:
        self.infos = {info.card_id: info for info in infos}
        self.logs = list(logs)
        self.saved = []

    async def list_all(self):
        return list(self.infos.values())

    async def get_by_card_id(self, card_id):
        return self.infos.get(card_id)

    async def get_due(self, before):
        return sorted(
            (info for info in self.infos.values() if info.due <= before),
            key=lambda info: info.due,
        )

    async def save(self, info):
        self.saved.append(info.card_id)
        self.infos[info.card_id] = info

    async def save_review_log(self, log):
        self.logs.append(log)

    async def list_review_logs(self):
        return self.logs


class HalfPointEvaluator:
    async def evaluate(self, request):
        assert request.score_step == 0.5
        return ExamEvaluation(score=0.5, is_correct=False, feedback="Teilweise")


CARDS = [
    Card(card_id="due", tags=["navigation"]),
    Card(card_id="later", tags=["navigation"]),
    Card(card_id="new", tags=["navigation"]),
    Card(card_id="weather", tags=["wetterkunde"]),
]


def _service(repo, limit=20) -> StudyService:
    return StudyService(
        InMemoryCardRepository(CARDS),
        repo,
        SchedulingService(),
        ExamBackedStudyAnswerEvaluator(HalfPointEvaluator()),
        new_card_limit_per_queue=limit,
    )


def _repo(**kwargs) -> InMemorySchedulingRepository:
    return InMemorySchedulingRepository(
        [
            CardSchedulingInfo(card_id="due", due=NOW - timedelta(days=1)),
            CardSchedulingInfo(card_id="later", due=NOW + timedelta(days=1)),
        ],
        **kwargs,
    )


def _ids(queue) -> list[str]:
    return [study_card.card.card_id for study_card in queue]


@pytest.mark.asyncio
async def test_loading_queues_introduces_new_cards_without_writing():
    repo = _repo()
    service = _service(repo)
    assert _ids(await service.get_due_cards(SksTopic.NAVIGATION)) == ["due", "new"]
    await service.get_practice_cards()
    assert repo.saved == []


@pytest.mark.asyncio
async def test_first_review_creates_the_schedule_of_a_new_card():
    repo = _repo()
    reviewed = await _service(repo).review_card("new", Rating.GOOD)
    assert reviewed.scheduling_info.due > NOW
    assert repo.saved == ["new"]
    assert [log.card_id for log in repo.logs] == ["new"]


@pytest.mark.asyncio
async def test_unknown_card_is_rejected():
    service = _service(_repo())
    with pytest.raises(NotFoundError):
        await service.review_card("missing", Rating.GOOD)
    with pytest.raises(NotFoundError):
        await service.evaluate_answer("missing", "Antwort")


@pytest.mark.asyncio
async def test_new_cards_are_limited_and_mixed_across_topics():
    queue = await _service(InMemorySchedulingRepository(), limit=3).get_due_cards()
    assert _ids(queue) == ["due", "weather", "later"]


@pytest.mark.asyncio
async def test_practice_queue_adds_upcoming_cards_up_to_the_limit():
    queue = await _service(_repo()).get_practice_cards(SksTopic.NAVIGATION)
    assert _ids(queue) == ["due", "new", "later"]
    limited = await _service(_repo(), limit=2).get_practice_cards(SksTopic.NAVIGATION)
    assert _ids(limited) == ["due", "new"]


@pytest.mark.asyncio
async def test_dashboard_counts_each_card_once_without_writing():
    repo = _repo()
    summary = await _service(repo).get_dashboard_summary()
    assert (summary.due_now, summary.available_cards) == (3, 4)
    assert repo.saved == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("days_ago", "expected"),
    [([0, 1, 2], 3), ([1, 2], 2), ([5, 6], 0), ([0, 2], 1), ([], 0)],
)
async def test_streak_ends_after_a_missed_day(days_ago, expected):
    logs = [
        ReviewLog(card_id="due", rating=Rating.GOOD, reviewed_at=NOW - timedelta(days=d))
        for d in days_ago
    ]
    summary = await _service(_repo(logs=logs)).get_dashboard_summary()
    assert summary.streak_days == expected


@pytest.mark.asyncio
async def test_partially_correct_answer_gets_partial_verdict():
    evaluation = await _service(_repo()).evaluate_answer("due", "Antwort")
    assert evaluation.awarded_points == 0.5
    assert evaluation.verdict is StudyAnswerVerdict.PARTIAL
    assert evaluation.suggested_rating == 2
