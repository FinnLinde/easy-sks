"""FastAPI router for card endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from card.controller.card_schemas import CardOut
from card.service.card_repository_port import CardRepositoryPort
from common.errors import NotFoundError

router = APIRouter(tags=["Cards"])


def get_card_repository() -> CardRepositoryPort:
    raise NotImplementedError("Must be overridden via app.dependency_overrides")


@router.get("/cards/{card_id}", response_model=CardOut)
async def get_card(
    card_id: str,
    card_repo: CardRepositoryPort = Depends(get_card_repository),
) -> CardOut:
    card = await card_repo.get_by_id(card_id)
    if card is None:
        raise NotFoundError(f"Card {card_id!r} not found")
    return CardOut.from_domain(card)
