from __future__ import annotations


def clamp_to_step(value: float, max_score: float, step: float) -> float:
    """Clamp a score to [0, max_score] and round it to the nearest step."""
    bounded = max(0.0, min(max_score, value))
    return round(bounded / step) * step
