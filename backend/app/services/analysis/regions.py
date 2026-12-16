"""Facial regions, photo-usability checks and the shared 0-100 finding score.

Everything here works on the SegFormer face-parsing map (CelebAMask-HQ labels) that the
wrinkle release already computes, so no extra model is loaded. Pure numpy: unit-testable
with synthetic label maps.

Thresholds are PROVISIONAL development values (proposal: tuned on the validation split and
frozen before the final test).
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

SKIN, NOSE, GLASSES, L_EYE, R_EYE, L_BROW, R_BROW = 1, 2, 3, 4, 5, 6, 7
MOUTH, U_LIP, L_LIP, HAIR, HAT = 10, 11, 12, 13, 14

# Region names are from the person's point of view (their left cheek is on the image's right).
REGIONS = ("forehead", "nose", "cheek_left", "cheek_right", "chin", "under_eye_left", "under_eye_right")


@dataclass(frozen=True)
class UsabilityThresholds:
    min_eye_px_ratio: float = 0.00025  # each eye's pixels / face pixels
    max_glasses_ratio: float = 0.02  # eyeglass pixels / face pixels
    max_forehead_hair: float = 0.55  # hair share of the forehead band
    max_yaw: float = 0.28  # |nose x - eye midpoint x| / inter-eye distance
    max_roll_deg: float = 18.0
    max_light_diff: float = 55.0  # |mean grey left half - right half| on skin
    min_skin_brightness: float = 55.0
    max_skin_brightness: float = 225.0


DEFAULT_USABILITY = UsabilityThresholds()

# Focus threshold for eye_sharpness(): sharp selfies measured 72-970, the same photos with a
# 1.5 px Gaussian blur measured <= 13.
EYE_SHARPNESS_MIN = 30.0


def eye_sharpness(cls: np.ndarray, gray: np.ndarray, width: int = 400) -> float | None:
    """Laplacian variance of the eye/brow area resized to a fixed width (scale independent)."""
    import cv2

    ys, xs = np.nonzero(np.isin(cls, (L_EYE, R_EYE, L_BROW, R_BROW)))
    if len(xs) < 50:
        return None
    crop = gray[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    h = max(1, round(width * crop.shape[0] / crop.shape[1]))
    crop = cv2.resize(crop, (width, h), interpolation=cv2.INTER_AREA)
    return float(cv2.Laplacian(crop, cv2.CV_64F).var())


def quality_thresholds():
    from ml.preprocessing.quality import DEFAULT_QUALITY_THRESHOLDS

    return replace(DEFAULT_QUALITY_THRESHOLDS, min_blur=EYE_SHARPNESS_MIN, version="0.2.0-eye-focus")


def _centre(mask: np.ndarray) -> tuple[float, float] | None:
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    return float(xs.mean()), float(ys.mean())


def _eye_centres(eyes: np.ndarray) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Centres of the two eyes, split by position (image-left, image-right).

    The parser's left/right eye labels are sometimes swapped or mixed on close-up selfies,
    so pose is measured from all eye pixels clustered into two groups along x (1-D k-means).
    """
    ys, xs = np.nonzero(eyes)
    if len(xs) < 2:
        return None
    a, b = float(xs.min()), float(xs.max())
    for _ in range(10):
        left = np.abs(xs - a) <= np.abs(xs - b)
        if left.all() or not left.any():
            return None
        a, b = float(xs[left].mean()), float(xs[~left].mean())
    return (a, float(ys[left].mean())), (b, float(ys[~left].mean()))


def usability_issues(
    cls: np.ndarray, gray: np.ndarray, t: UsabilityThresholds = DEFAULT_USABILITY
) -> list[str]:
    """Reasons the photo should be retaken; empty list = usable."""
    face = np.isin(cls, (SKIN, NOSE, L_EYE, R_EYE, L_BROW, R_BROW, MOUTH, U_LIP, L_LIP))
    n = max(1, int(face.sum()))
    reasons: list[str] = []

    le, re_ = cls == L_EYE, cls == R_EYE
    if le.sum() / n < t.min_eye_px_ratio or re_.sum() / n < t.min_eye_px_ratio:
        reasons.append("eyes_not_visible")
    if (cls == GLASSES).sum() / n > t.max_glasses_ratio:
        reasons.append("glasses")

    # Forehead band: rows between the top of the face and the brows, within the face columns.
    ys, xs = np.nonzero(face)
    brows = np.isin(cls, (L_BROW, R_BROW))
    if len(ys) and brows.any():
        top, brow_y = ys.min(), int(np.nonzero(brows)[0].min())
        x0, x1 = np.percentile(xs, 15), np.percentile(xs, 85)
        band = cls[max(0, top - (brow_y - top) // 2) : brow_y, int(x0) : int(x1)]
        hair, skin = np.isin(band, (HAIR, HAT)).sum(), (band == SKIN).sum()
        if hair + skin and hair / (hair + skin) > t.max_forehead_hair:
            reasons.append("hair_covers_face")

    pair, cn = _eye_centres(le | re_), _centre(cls == NOSE)
    if pair and cn:
        cl, cr = pair
        dist = max(1.0, abs(cl[0] - cr[0]))
        if abs(cn[0] - (cl[0] + cr[0]) / 2) / dist > t.max_yaw:
            reasons.append("head_not_frontal")
        elif abs(np.degrees(np.arctan2(cl[1] - cr[1], abs(cl[0] - cr[0])))) > t.max_roll_deg:
            reasons.append("head_tilted")

    skin = cls == SKIN
    if skin.sum() > 500:
        mean = float(gray[skin].mean())
        if mean < t.min_skin_brightness:
            reasons.append("too_dark")
        elif mean > t.max_skin_brightness:
            reasons.append("overexposed")
        sx = np.nonzero(skin)[1]
        mid = np.median(sx)
        left, right = skin.copy(), skin.copy()
        left[:, int(mid) :] = False
        right[:, : int(mid)] = False
        if (
            left.any()
            and right.any()
            and abs(float(gray[left].mean()) - float(gray[right].mean())) > t.max_light_diff
        ):
            reasons.append("uneven_lighting")
    return reasons


def region_masks(cls: np.ndarray) -> dict[str, np.ndarray]:
    """Boolean masks for the facial regions, derived from eyes/brows/nose/mouth positions."""
    h, w = cls.shape
    skin = cls == SKIN
    out = {r: np.zeros((h, w), bool) for r in REGIONS}
    out["nose"] = cls == NOSE
    eyes = np.isin(cls, (L_EYE, R_EYE))
    brows = np.isin(cls, (L_BROW, R_BROW))
    mouth = np.isin(cls, (MOUTH, U_LIP, L_LIP))
    nose = cls == NOSE
    if not (eyes.any() and nose.any() and mouth.any()):
        return out
    yy, xx = np.mgrid[0:h, 0:w]
    ey = np.nonzero(eyes)
    eye_top, eye_bot = ey[0].min(), ey[0].max()
    eye_h = max(4, eye_bot - eye_top)
    brow_y = np.nonzero(brows)[0].min() if brows.any() else eye_top - eye_h
    ny = np.nonzero(nose)
    nose_x0, nose_x1 = ny[1].min(), ny[1].max()
    my = np.nonzero(mouth)
    mouth_bot = my[0].max()
    face_cx = (nose_x0 + nose_x1) / 2

    out["forehead"] = skin & (yy < brow_y)
    out["chin"] = skin & (yy > mouth_bot)
    cheeks = skin & (yy > eye_bot + eye_h * 0.6) & (yy < mouth_bot)
    out["cheek_left"] = cheeks & (xx > nose_x1)  # person's left = image right
    out["cheek_right"] = cheeks & (xx < nose_x0)
    under = skin & (yy > eye_bot) & (yy <= eye_bot + eye_h * 1.6)
    for name, eye_label, side in (
        ("under_eye_left", L_EYE, xx > face_cx),
        ("under_eye_right", R_EYE, xx < face_cx),
    ):
        e = np.nonzero(cls == eye_label)
        if len(e[1]):
            pad = (e[1].max() - e[1].min()) * 0.2
            out[name] = under & side & (xx >= e[1].min() - pad) & (xx <= e[1].max() + pad)
    return out


def region_box(mask: np.ndarray) -> tuple[float, float, float, float] | None:
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    h, w = mask.shape
    return xs.min() / w, ys.min() / h, (xs.max() + 1) / w, (ys.max() + 1) / h


# ---- shared 0-100 finding score -------------------------------------------------------
# One scale for every model: 0-24 low, 25-49 medium, 50-74 high, 75-100 very high.
LEVELS = ((25, "low"), (50, "medium"), (75, "high"), (101, "very_high"))


def level(score: int) -> str:
    return next(name for limit, name in LEVELS if score < limit)


def acne_score(probs: list[float]) -> int:
    """Expected ACNE04 grade (mild..very severe = 0..3) mapped to band centres 12/37/62/87."""
    e = sum(i * p for i, p in enumerate(probs))
    return int(round(min(100.0, 12.5 + e * 25.0)))


WRINKLE_FULL_SCALE = 0.08  # 8 % of the face skin covered by fine lines = 100


def wrinkle_score(area_ratio: float) -> int:
    return int(round(min(100.0, area_ratio / WRINKLE_FULL_SCALE * 100.0)))


def under_eye_score(probability: float) -> int:
    return int(round(probability * 100.0))
