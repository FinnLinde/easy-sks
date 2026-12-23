from __future__ import annotations

from typing import Protocol

from card.model.card import Card


class CardRepositoryPort(Protocol):
    """Port for card lookups offered by the card API."""

    async def get_by_id(self, card_id: str) -> Card | None:
        ...
