"""Application service that orchestrates the card and scheduling domains.

All cross-domain composition lives here -- neither the card nor the
scheduling domain imports from the other.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from card.model.card import Card
from common.errors import NotFoundError
from scheduling.model.card_scheduling_info import CardSchedulingInfo
from scheduling.model.rating import Rating
from scheduling.model.review_log import ReviewLog
from scheduling.service.scheduling_service import SchedulingService

from study.model.dashboard_summary import DashboardSummary
from study.model.answer_evaluation import StudyAnswerEvaluation, StudyAnswerVerdict
from study.model.sks_topic import SksTopic
from study.model.study_card import StudyCard
from study.service.answer_evaluator_port import (
    StudyAnswerEvaluationRequest,
    StudyAnswerEvaluatorPort,
)
from study.service.card_repository_port import CardRepositoryPort
from study.service.scheduling_repository_port import SchedulingRepositoryPort

DEFAULT_NEW_CARD_LIMIT_PER_QUEUE = 20


class StudyService:
    """Provides study operations by composing card and scheduling domains."""

    def __init__(
        self,
        card_repo: CardRepositoryPort,
        scheduling_repo: SchedulingRepositoryPort,
        scheduling_service: SchedulingService,
        answer_evaluator: StudyAnswerEvaluatorPort | None = None,
        new_card_limit_per_queue: int = DEFAULT_NEW_CARD_LIMIT_PER_QUEUE,
    ) -> None:
        self._card_repo = card_repo
        self._scheduling_repo = scheduling_repo
        self._scheduling_service = scheduling_service
        self._answer_evaluator = answer_evaluator
        self._new_card_limit_per_queue = max(0, new_card_limit_per_queue)

    async def get_due_cards(self, topic: SksTopic | None = None) -> list[StudyCard]:
        cards = await self._load_cards(topic)
        return await self._build_due_queue(cards, persist_new_cards=True)

    async def get_practice_cards(
        self, topic: SksTopic | None = None
    ) -> list[StudyCard]:
        cards = await self._load_cards(topic)
        due_queue = await self._build_due_queue(cards, persist_new_cards=True)
        return await self._extend_to_practice_queue(due_queue, cards)

    async def _load_cards(self, topic: SksTopic | None) -> dict[str, Card]:
        cards = (
            await self._card_repo.get_by_tags([topic.value])
            if topic is not None
            else await self._card_repo.list_all()
        )
        return {card.card_id: card for card in cards}

    async def _build_due_queue(
        self,
        cards: dict[str, Card],
        persist_new_cards: bool,
    ) -> list[StudyCard]:
        now = datetime.now(timezone.utc)
        due_infos = await self._scheduling_repo.get_due(before=now)
        queue = [
            StudyCard(card=cards[info.card_id], scheduling_info=info)
            for info in due_infos
            if info.card_id in cards
        ]
        new_cards = await self._pick_new_cards(
            cards, limit=self._new_card_limit_per_queue - len(queue)
        )
        if persist_new_cards:
            for study_card in new_cards:
                await self._scheduling_repo.save(study_card.scheduling_info)
        return queue + new_cards

    async def _extend_to_practice_queue(
        self,
        due_queue: list[StudyCard],
        cards: dict[str, Card],
    ) -> list[StudyCard]:
        remaining = self._new_card_limit_per_queue - len(due_queue)
        if remaining <= 0:
            return due_queue

        queued_ids = {study_card.card.card_id for study_card in due_queue}
        upcoming = sorted(
            (
                info
                for info in await self._scheduling_repo.list_all()
                if info.card_id in cards and info.card_id not in queued_ids
            ),
            key=lambda info: (
                info.due,
                info.last_review or datetime.min.replace(tzinfo=timezone.utc),
                info.card_id,
            ),
        )
        return due_queue + [
            StudyCard(card=cards[info.card_id], scheduling_info=info)
            for info in upcoming[:remaining]
        ]

    async def _pick_new_cards(
        self,
        cards: dict[str, Card],
        limit: int,
    ) -> list[StudyCard]:
        if limit <= 0:
            return []

        known_ids = {info.card_id for info in await self._scheduling_repo.list_all()}
        new_cards = [card for card_id, card in cards.items() if card_id not in known_ids]
        return [
            StudyCard(
                card=card,
                scheduling_info=CardSchedulingInfo(card_id=card.card_id),
            )
            for card in new_cards[:limit]
        ]

    async def review_card(self, card_id: str, rating: Rating) -> StudyCard:
        scheduling_info = await self._scheduling_repo.get_by_card_id(card_id)
        if scheduling_info is None:
            raise NotFoundError(f"No scheduling info found for card {card_id!r}")

        card = await self._card_repo.get_by_id(card_id)
        if card is None:
            raise NotFoundError(f"Card {card_id!r} not found")

        updated_info, review_log = self._scheduling_service.review_card(
            scheduling_info, rating
        )
        await self._scheduling_repo.save(updated_info)
        await self._scheduling_repo.save_review_log(review_log)

        return StudyCard(card=card, scheduling_info=updated_info)

    async def evaluate_answer(
        self,
        card_id: str,
        user_answer: str,
    ) -> StudyAnswerEvaluation:
        if self._answer_evaluator is None:
            raise RuntimeError("Study answer evaluator is not configured")

        scheduling_info = await self._scheduling_repo.get_by_card_id(card_id)
        if scheduling_info is None:
            raise NotFoundError(f"No scheduling info found for card {card_id!r}")

        card = await self._card_repo.get_by_id(card_id)
        if card is None:
            raise NotFoundError(f"Card {card_id!r} not found")

        payload = await self._answer_evaluator.evaluate(
            StudyAnswerEvaluationRequest(
                question_text=card.front.plain_text,
                short_answer=card.short_answer,
                reference_answer=card.answer.plain_text,
                user_answer=user_answer,
                max_points=1.0,
            )
        )

        awarded_points = max(0.0, min(payload.max_points, payload.awarded_points))
        verdict = _verdict_for_ratio(awarded_points, payload.max_points)
        suggested_rating = _suggested_rating_for_ratio(awarded_points, payload.max_points)

        return StudyAnswerEvaluation(
            card_id=card_id,
            awarded_points=round(awarded_points * 2) / 2,
            max_points=payload.max_points,
            verdict=verdict,
            reasoning_summary=payload.reasoning_summary,
            mistakes=payload.mistakes,
            missing_points=payload.missing_points,
            improved_answer_suggestion=payload.improved_answer_suggestion,
            suggested_rating=suggested_rating,
        )

    async def get_dashboard_summary(self) -> DashboardSummary:
        cards = await self._load_cards(topic=None)
        due_cards = await self._build_due_queue(cards, persist_new_cards=False)
        practice_cards = await self._extend_to_practice_queue(due_cards, cards)
        review_logs = await self._scheduling_repo.list_review_logs()

        due_by_topic: dict[str, int] = {topic.value: 0 for topic in SksTopic}
        for study_card in due_cards:
            for topic in SksTopic:
                if topic.value in study_card.card.tags:
                    due_by_topic[topic.value] += 1
                    break

        recommended_topic = None
        max_due_count = 0
        for topic, count in due_by_topic.items():
            if count > max_due_count:
                max_due_count = count
                recommended_topic = topic

        today_utc = datetime.now(timezone.utc).date()
        reviewed_today = sum(
            1 for log in review_logs if log.reviewed_at.astimezone(timezone.utc).date() == today_utc
        )
        streak_days = _calculate_streak_days(review_logs, today_utc)

        return DashboardSummary(
            due_now=len(due_cards),
            reviewed_today=reviewed_today,
            streak_days=streak_days,
            due_by_topic=due_by_topic,
            recommended_topic=recommended_topic,
            available_cards=len(practice_cards),
        )


def _calculate_streak_days(review_logs: list[ReviewLog], today: date) -> int:
    activity_days: set[date] = {
        log.reviewed_at.astimezone(timezone.utc).date()
        for log in review_logs
    }
    cursor = today if today in activity_days else today - timedelta(days=1)
    streak = 0

    while cursor in activity_days:
        streak += 1
        cursor -= timedelta(days=1)

    return streak


def _verdict_for_ratio(
    awarded_points: float,
    max_points: float,
) -> StudyAnswerVerdict:
    ratio = awarded_points / max_points if max_points > 0 else 0.0
    if ratio >= 0.9:
        return StudyAnswerVerdict.FULL
    if ratio >= 0.45:
        return StudyAnswerVerdict.PARTIAL
    return StudyAnswerVerdict.INCORRECT


def _suggested_rating_for_ratio(
    awarded_points: float,
    max_points: float,
) -> int:
    ratio = awarded_points / max_points if max_points > 0 else 0.0
    if ratio >= 0.9:
        return 4
    if ratio >= 0.65:
        return 3
    if ratio >= 0.35:
        return 2
    return 1
