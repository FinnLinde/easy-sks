"""Card response schemas shared by all APIs that expose cards."""

from __future__ import annotations

from pydantic import BaseModel

from card.model.card import Card
from card.model.card_content import CardContent
from card.model.card_image import CardImage


class CardImageOut(BaseModel):
    image_id: str
    storage_key: str
    alt_text: str | None = None

    @classmethod
    def from_domain(cls, image: CardImage) -> CardImageOut:
        return cls(
            image_id=image.image_id,
            storage_key=image.storage_key,
            alt_text=image.alt_text,
        )


class CardContentOut(BaseModel):
    text: str
    images: list[CardImageOut]

    @classmethod
    def from_domain(cls, content: CardContent) -> CardContentOut:
        return cls(
            text=content.text,
            images=[CardImageOut.from_domain(image) for image in content.images],
        )


class CardOut(BaseModel):
    card_id: str
    front: CardContentOut
    answer: CardContentOut
    short_answer: list[str]
    tags: list[str]
    exam_sheets: list[int]

    @classmethod
    def from_domain(cls, card: Card) -> CardOut:
        return cls(
            card_id=card.card_id,
            front=CardContentOut.from_domain(card.front),
            answer=CardContentOut.from_domain(card.answer),
            short_answer=card.short_answer,
            tags=card.tags,
            exam_sheets=card.exam_sheets,
        )
