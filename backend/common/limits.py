from __future__ import annotations

from typing import Annotated

from pydantic import StringConstraints

AnswerText = Annotated[str, StringConstraints(max_length=10_000)]
