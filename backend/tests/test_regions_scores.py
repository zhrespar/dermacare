
from app.services.analysis import regions as rg


def test_level_bands_shared():
    assert [rg.level(s) for s in (0, 24, 25, 49, 50, 74, 75, 100)] == [
        "low",
        "low",
        "medium",
        "medium",
        "high",
        "high",
        "very_high",
        "very_high",
    ]


def test_scores_are_0_100():
    assert 0 <= rg.under_eye_score(0.53) <= 100
    assert rg.wrinkle_score(1.0) == 100
