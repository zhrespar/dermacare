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
from dataclasses import dataclass
from pathlib import Path

from app.schemas.analysis import AcneOut, AnalysisResponse, QualityOut, UnderEyeOut, WrinkleOut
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
            wrinkle = WrinklePredictor(models_dir / "wrinkle", models_dir / "wrinkle/official_src", "cpu")
            _models = _Models(acne, undereye, wrinkle, "cpu")
    return _models


def _face_box(wrinkle, rgb):
    """Face box + face pixel ratio from the SegFormer face parser in the wrinkle release."""
    import numpy as np
    import torch
    import torch.nn.functional as F
    from PIL import Image

    inputs = wrinkle.processor(images=Image.fromarray(rgb), return_tensors="pt")
    with torch.inference_mode():
        logits = wrinkle.parser(**{k: v.to(wrinkle.device) for k, v in inputs.items()}).logits
    cls = F.interpolate(logits.float(), size=rgb.shape[:2], mode="bilinear").argmax(1)[0].numpy()
    face = np.isin(cls, FACE_LABELS)
    if face.sum() < 0.01 * face.size:
        return None, 0.0
    ys, xs = np.nonzero(face)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1), float(face.mean())


def _crop(rgb, box, scale: float, aspect: float):
    """Expand the face box by `scale`, force width/height = aspect, clamp to the image."""
    h, w = rgb.shape[:2]
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bh = max(y1 - y0, (x1 - x0) / aspect) * scale
    bw = bh * aspect
    a, b = int(max(0, cx - bw / 2)), int(max(0, cy - bh / 2))
    c, d = int(min(w, cx + bw / 2)), int(min(h, cy + bh / 2))
    return rgb[b:d, a:c]


def run_real_analysis(data: bytes, models_dir: str | Path) -> AnalysisResponse:
    import cv2
    import numpy as np
    import torch
    from PIL import Image, ImageOps

    from ml.inference.undereye_inference import predict_batch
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

    box, _ = _face_box(m.wrinkle, rgb)
    metrics = compute_metrics(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), box, 1 if box else 0)
    rep = decide_quality(metrics)
    quality = QualityOut(status=rep.status.value, reasons=rep.reasons)
    if quality.status != "accepted":
        return stop(quality)

    # 1) Acne severity (whole-face crop, ACNE04-like framing).
    face = Image.fromarray(_crop(rgb, box, 1.15, 1.0))
    a = m.acne.predict(face)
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
    sq = Image.fromarray(_crop(rgb, box, 1.35, 1.0)).resize((1024, 1024), Image.BILINEAR)
    w = m.wrinkle.predict(np.asarray(sq, dtype=np.uint8))
    roi = w["roi"]
    pred = w["prediction"] & roi
    conf = float(w["probability"][pred].mean()) if pred.any() else 0.0
    wrinkles = WrinkleOut(
        affected_area_ratio=round(float(pred.sum()) / max(1, int(roi.sum())), 4),
        mean_confidence=round(conf, 4) if pred.any() else 1.0,
    )
    versions["wrinkles"] = "ffhq-wrinkle-unet-v1.0 (2-stage, frozen)"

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
        model_versions=versions,
        thresholds_version=DEFAULT_THRESHOLDS.version,
        disclaimer=DISCLAIMER,
    )
