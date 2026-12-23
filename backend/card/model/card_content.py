from __future__ import annotations

import re
from dataclasses import dataclass, field

from card.model.card_image import CardImage

_IMAGE_MARKER = re.compile(r"\[image:[^\]]*\]\s*")


@dataclass
class CardContent:
    """A piece of card content combining text and optional images."""

    text: str = ""
    images: list[CardImage] = field(default_factory=list)

    @property
    def plain_text(self) -> str:
        """Text without the inline ``[image: ...]`` markers."""
        return _IMAGE_MARKER.sub("", self.text).strip()
