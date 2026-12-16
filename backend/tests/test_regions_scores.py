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


def _face(nose_x: int, swap_mixed: bool = False):
    import numpy as np

    cls = np.full((200, 200), rg.SKIN, dtype=np.uint8)
    cls[60:70, 50:70] = rg.L_BROW
    cls[60:70, 130:150] = rg.R_BROW
    left, right = (slice(55, 75), slice(125, 145))
    cls[80:90, left] = rg.R_EYE if swap_mixed else rg.L_EYE
    cls[80:90, right] = rg.R_EYE
    if swap_mixed:  # parser put both labels on both eyes (seen on close-up selfies)
        cls[80:83, left] = rg.L_EYE
        cls[80:83, right] = rg.L_EYE
    cls[95:130, nose_x - 8 : nose_x + 8] = rg.NOSE
    cls[150:160, 80:120] = rg.U_LIP
    return cls, np.full((200, 200), 140, dtype=np.uint8)


def test_frontal_face_accepted_even_with_mixed_eye_labels():
    cls, gray = _face(100, swap_mixed=True)
    assert "head_not_frontal" not in rg.usability_issues(cls, gray)


def test_turned_face_rejected():
    cls, gray = _face(150)
    assert "head_not_frontal" in rg.usability_issues(cls, gray)
