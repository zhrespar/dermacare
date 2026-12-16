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


def test_assistant_guides_missing_profile():
    from app.services.llm.assistant import UserState, next_actions

    empty = UserState()
    assert next_actions("Bana hangisi uygun?", empty) == ["complete_profile", "start_analysis"]
    assert "build_routine" in next_actions("Sabah rutinim nasıl olmalı?", UserState(profile="skin_type=dry"))
    assert next_actions("Niasinamid içeren serumlar hangileri?", None) == []
