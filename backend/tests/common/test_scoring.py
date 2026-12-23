import pytest

from common.scoring import clamp_to_step


@pytest.mark.parametrize(
    ("value", "max_score", "step", "expected"),
    [
        (0.5, 1.0, 0.5, 0.5),
        (1.4, 2.0, 1.0, 1.0),
        (9.0, 2.0, 1.0, 2.0),
        (-1.0, 2.0, 0.5, 0.0),
    ],
)
def test_clamp_to_step(value, max_score, step, expected):
    assert clamp_to_step(value, max_score, step) == expected
