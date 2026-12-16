"""REAL ANALYSIS SERVICE — the team's trained research models (ANALYSIS_BACKEND=torch).

Pipeline: format gate -> face parsing (SegFormer, part of the wrinkle release) -> quality
gate (OpenCV) -> acne severity (V13 ConvNeXt-Tiny, ACNE04) -> under-eye bags (ConvNeXt-Tiny,
CelebA, Platt-calibrated) -> wrinkle segmentation (FFHQ-Wrinkle U-Net V1) -> triage.

Every model is loaded through the team's own loader, which verifies SHA-256 hashes, so a
wrong or altered weight file never runs. Weights live outside git (MODELS_DIR).

Known limits, reported with every result (model_versions / triage reasons):
  * Acne V13 grades the whole image (4 levels); it does not localise lesions.
  * The selfie -> model crops below are DermaCare adapters (face box from parsing). They are
    NOT the verified research preprocessing (CelebA alignment / FFHQ 1024 alignment), so
    results on phone selfies are not validated.
"""

from __future__ import annotations

import io
import threading
import uuid
from dataclasses import dataclass, replace
from pathlib import Path

from app.schemas.analysis import (
    AcneOut,
    AnalysisResponse,
    FindingScore,
    QualityOut,
    RegionDetail,
    UnderEyeOut,
    WrinkleOut,
)
from app.services.analysis import regions as rg
from app.services.analysis.mock import DISCLAIMER, SEVERITY, basic_quality_check
from app.services.analysis.triage import DEFAULT_THRESHOLDS, triage

FACE_LABELS = tuple(range(1, 13))  # face-parsing classes skin..lower lip (no hair/neck/cloth)
ADAPTER_VERSION = "selfie-adapter-0.1"


@dataclass
class _Models:
    acne: object
    undereye: object
    wrinkle: object
    device: str


_lock = threading.Lock()
_models: _Models | None = None


def models_available(models_dir: str | Path) -> dict[str, bool]:
    d = Path(models_dir)
    return {
        "acne": (d / "acne/best_internal_accuracy.pt").is_file(),
        "under_eye": (d / "undereye/convnext_tiny.pth").is_file(),
        "wrinkles": (d / "wrinkle/01_Models/UNet/stage2_unet.pth").is_file()
        and (d / "wrinkle/official_src/.git").exists(),
    }


def _load(models_dir: Path) -> _Models:
    global _models
    with _lock:
        if _models is None:
            import os

            import torch

            # Request handlers run in worker threads where torch may default to one core.
            torch.set_num_threads(max(1, (os.cpu_count() or 2) - 1))
            from ml.inference.acne_inference import AcnePredictor
            from ml.inference.undereye_model import load_model
            from ml.inference.wrinkle_inference import WrinklePredictor

            acne = AcnePredictor(models_dir / "acne/best_internal_accuracy.pt", "v13", "cpu")
            undereye = load_model(models_dir / "undereye/convnext_tiny.pth", "cpu")
            # The 1024px two-stage wrinkle U-Net dominates latency; use the Apple GPU when present
            # (identical masks, ~10x faster than CPU on an M-series Mac).
            wdev = "mps" if torch.backends.mps.is_available() else "cpu"
            wrinkle = WrinklePredictor(models_dir / "wrinkle", models_dir / "wrinkle/official_src", wdev)
            _models = _Models(acne, undereye, wrinkle, "cpu")
    return _models


def _parse(wrinkle, rgb):
    """Per-pixel CelebAMask-HQ labels from the SegFormer face parser in the wrinkle release."""
    import torch
    import torch.nn.functional as F
    from PIL import Image

    inputs = wrinkle.processor(images=Image.fromarray(rgb), return_tensors="pt")
    with torch.inference_mode():
        logits = wrinkle.parser(**{k: v.to(wrinkle.device) for k, v in inputs.items()}).logits
    return F.interpolate(logits.float(), size=rgb.shape[:2], mode="bilinear").argmax(1)[0].cpu().numpy()


def _face_box(wrinkle, rgb):
    """Face box + face pixel ratio from the SegFormer face parser in the wrinkle release."""
    import numpy as np
    import torch
    import torch.nn.functional as F
    from PIL import Image

    inputs = wrinkle.processor(images=Image.fromarray(rgb), return_tensors="pt")
    with torch.inference_mode():
        logits = wrinkle.parser(**{k: v.to(wrinkle.device) for k, v in inputs.items()}).logits
    cls = F.interpolate(logits.float(), size=rgb.shape[:2], mode="bilinear").argmax(1)[0].cpu().numpy()
    face = np.isin(cls, FACE_LABELS)
    if face.sum() < 0.01 * face.size:
        return None, 0.0
    ys, xs = np.nonzero(face)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1), float(face.mean())


def _crop(rgb, box, scale: float, aspect: float):
    """Expand the face box by `scale`, force width/height = aspect, clamp to the image."""
    a, b, c, d = _crop_coords(rgb.shape, box, scale, aspect)
    return rgb[b:d, a:c]


def _crop_coords(shape, box, scale: float, aspect: float):
    h, w = shape[:2]
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bh = max(y1 - y0, (x1 - x0) / aspect) * scale
    bw = bh * aspect
    a, b = int(max(0, cx - bw / 2)), int(max(0, cy - bh / 2))
    c, d = int(min(w, cx + bw / 2)), int(min(h, cy + bh / 2))
    return a, b, c, d


def _acne_attention(predictor, face_img):
    """Spatial attention of the GlobalLocal acne model over its stage-2 tokens (h x w grid)."""
    import torch

    from ml.inference.acne_inference import PREPROCESS

    net = predictor.model
    x = PREPROCESS(face_img).unsqueeze(0).to(predictor.device)
    with torch.inference_mode():
        bb = net.ce.backbone
        s2 = bb.stages[2](bb.stages[1](bb.stages[0](bb.stem(x))))
        g = s2.shape[-2:]
        tok = getattr(net, net.norm_name)(s2.flatten(2).transpose(1, 2))
        att = torch.softmax(net.attention(tok), dim=1)[0, :, 0]
    return att.reshape(g).float().cpu().numpy()


def run_real_analysis(data: bytes, models_dir: str | Path) -> AnalysisResponse:
    import cv2
    import numpy as np
    import torch
    from PIL import Image, ImageOps

    from ml.inference.undereye_inference import predict_batch
    from ml.preprocessing.quality import DEFAULT_QUALITY_THRESHOLDS as DEFAULT_QUALITY
    from ml.preprocessing.quality import compute_metrics, decide_quality

    aid = str(uuid.uuid4())
    gate = basic_quality_check(data)
    versions = {"thresholds": DEFAULT_THRESHOLDS.version, "adapter": ADAPTER_VERSION}

    def stop(q: QualityOut) -> AnalysisResponse:
        return AnalysisResponse(
            id=aid,
            is_mock=False,
            quality=q,
            triage=triage(q, None, None, None),
            acne=None,
            wrinkles=None,
            under_eye=None,
            model_versions=versions,
            thresholds_version=DEFAULT_THRESHOLDS.version,
            disclaimer=DISCLAIMER,
        )

    if gate.status != "accepted":
        return stop(gate)

    m = _load(Path(models_dir))
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    img.thumbnail((1600, 1600))
    rgb = np.asarray(img, dtype=np.uint8)

    cls = _parse(m.wrinkle, rgb)
    face_px = np.isin(cls, FACE_LABELS)
    box = None
    if face_px.sum() >= 0.01 * face_px.size:
        ys, xs = np.nonzero(face_px)
        box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    metrics = compute_metrics(bgr, box, 1 if box else 0)
    sharp = rg.eye_sharpness(cls, cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
    if sharp is not None:
        # Whole-face Laplacian variance flags smooth (or made-up) skin as blurry; measure focus
        # on the eye/brow area at a fixed scale instead.
        metrics = replace(metrics, blur_score=sharp)
    rep = decide_quality(metrics, rg.quality_thresholds() if sharp is not None else DEFAULT_QUALITY)
    reasons = list(rep.reasons)
    if box is not None and rep.status.value != "out_of_scope":
        # Proposal: eyes/under-eye visible, no hair/glasses occlusion, frontal pose, even light.
        reasons += [
            r for r in rg.usability_issues(cls, cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)) if r not in reasons
        ]
    status = rep.status.value if rep.status.value == "out_of_scope" else ("retake" if reasons else "accepted")
    quality = QualityOut(status=status, reasons=reasons)
    if quality.status != "accepted":
        return stop(quality)
    full_regions = rg.region_masks(cls)

    # 1) Acne severity (whole-face crop, ACNE04-like framing).
    fa, fb, fc, fd = _crop_coords(rgb.shape, box, 1.15, 1.0)
    face = Image.fromarray(rgb[fb:fd, fa:fc])
    a = m.acne.predict(face)
    att = _acne_attention(m.acne, face)
    att_full = np.asarray(Image.fromarray(att).resize((fc - fa, fd - fb), Image.BILINEAR), dtype=np.float64)
    att_full /= max(att_full.sum(), 1e-9)
    probs = [a["scores"][k] for k in ("Mild", "Moderate", "Severe", "Very Severe")]
    acne = AcneOut(lesion_count=0, lesions=[], severity=SEVERITY[a["class_id"]], severity_probabilities=probs)
    versions["acne"] = "v13-global-local-convnext-tiny (ACNE04, frozen)"

    # 2) Under-eye bags (CelebA-like 178x218 framing -> 224x224, ImageNet normalisation).
    ue_img = Image.fromarray(_crop(rgb, box, 1.45, 178 / 218)).resize((224, 224), Image.BILINEAR)
    x = torch.from_numpy(np.asarray(ue_img, dtype=np.float32) / 255.0).permute(2, 0, 1)
    mean = torch.tensor([0.485, 0.456, 0.406])[:, None, None]
    std = torch.tensor([0.229, 0.224, 0.225])[:, None, None]
    u = predict_batch(m.undereye, ((x - mean) / std).unsqueeze(0), use_amp=False)[0]
    under_eye = UnderEyeOut(present=bool(u["prediction"]), probability=u["calibrated_probability"])
    versions["under_eye"] = "convnext-tiny-clean-v2 (CelebA, Platt, thr 0.38)"

    # 3) Wrinkles (square face crop -> 1024x1024, FFHQ-like framing).
    sa, sb, sc, sd = _crop_coords(rgb.shape, box, 1.35, 1.0)
    sq = Image.fromarray(rgb[sb:sd, sa:sc]).resize((1024, 1024), Image.BILINEAR)
    w = m.wrinkle.predict(np.asarray(sq, dtype=np.uint8))
    roi = w["roi"]
    pred = w["prediction"] & roi
    conf = float(w["probability"][pred].mean()) if pred.any() else 0.0
    wrinkles = WrinkleOut(
        affected_area_ratio=round(float(pred.sum()) / max(1, int(roi.sum())), 4),
        mean_confidence=round(conf, 4) if pred.any() else 1.0,
    )
    versions["wrinkles"] = "ffhq-wrinkle-unet-v1.0 (2-stage, frozen)"

    # Regional breakdown: acne-model attention share and wrinkle coverage per facial region.
    wr_full = np.zeros(rgb.shape[:2], bool)
    wr_full[sb:sd, sa:sc] = (
        np.asarray(Image.fromarray(pred.astype(np.uint8) * 255).resize((sc - sa, sd - sb), Image.NEAREST)) > 0
    )
    details = []
    for name in rg.REGIONS:
        mask = full_regions[name]
        bx = rg.region_box(mask)
        if bx is None or mask.sum() < 50:
            continue
        focus = float(att_full[mask[fb:fd, fa:fc]].sum()) if mask[fb:fd, fa:fc].any() else 0.0
        details.append(
            RegionDetail(
                region=name,
                box=[round(v, 4) for v in bx],
                acne_focus=round(min(1.0, focus), 4) if not name.startswith("under_eye") else None,
                wrinkle_ratio=round(float((wr_full & mask).sum()) / float(mask.sum()), 4),
            )
        )
    total = sum(d.acne_focus or 0.0 for d in details)
    if total > 0:  # share of the in-face attention, so regions sum to 1
        for d in details:
            if d.acne_focus is not None:
                d.acne_focus = round(d.acne_focus / total, 4)
    sc_acne = rg.acne_score(probs)
    sc_wr = rg.wrinkle_score(wrinkles.affected_area_ratio)
    sc_ue = rg.under_eye_score(under_eye.probability)
    scores = {
        "acne": FindingScore(score=sc_acne, level=rg.level(sc_acne)),
        "wrinkles": FindingScore(score=sc_wr, level=rg.level(sc_wr)),
        "under_eye": FindingScore(score=sc_ue, level=rg.level(sc_ue)),
    }

    t = triage(quality, acne, wrinkles, under_eye)
    t.reasons.append("selfie_preprocessing_not_validated")
    return AnalysisResponse(
        id=aid,
        is_mock=False,
        quality=quality,
        triage=t,
        acne=acne,
        wrinkles=wrinkles,
        under_eye=under_eye,
        regions=[],
        scores=scores,
        region_details=details,
        model_versions=versions,
        thresholds_version=DEFAULT_THRESHOLDS.version,
        disclaimer=DISCLAIMER,
    )
