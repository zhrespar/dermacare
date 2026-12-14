"""Frozen Under-Eye inference and Platt calibration.

Input:
    RGB, normalized float tensor [N, 3, 224, 224]
    from the verified research preprocessing pipeline.

This module is not a medical diagnostic tool.
"""

from contextlib import nullcontext

import numpy as np
import torch
from scipy.special import expit

CALIBRATION_A = 0.8422601896711568
CALIBRATION_B = -0.5856694418180198
DECISION_THRESHOLD = 0.38


@torch.inference_mode()
def predict_batch(model, tensors, use_amp=True):

    if tensors.ndim != 4:
        raise ValueError("Expected [N, 3, 224, 224] input.")

    if tuple(tensors.shape[1:]) != (3, 224, 224):
        raise ValueError("Incorrect input dimensions.")

    if not tensors.is_floating_point():
        raise TypeError("Input must be a floating-point tensor.")

    if not torch.isfinite(tensors).all():
        raise ValueError("Non-finite input values.")

    device = next(model.parameters()).device

    tensors = tensors.to(device=device, dtype=torch.float32)

    model.eval()

    context = (
        torch.autocast(device_type="cuda", dtype=torch.float16)
        if use_amp and device.type == "cuda"
        else nullcontext()
    )

    with context:
        logits = model(tensors).reshape(-1)

    z = logits.float().cpu().numpy().astype(np.float64)

    if not np.isfinite(z).all():
        raise ValueError("Non-finite model outputs.")

    p_raw = expit(z)

    p_calibrated = expit(CALIBRATION_A * z + CALIBRATION_B)

    results = []

    for raw, calibrated, logit_value in zip(p_raw, p_calibrated, z, strict=True):
        prediction = int(calibrated >= DECISION_THRESHOLD)

        results.append(
            {
                "target": "Bags_Under_Eyes",
                "prediction": prediction,
                "label": ("present" if prediction else "absent"),
                "raw_logit": float(logit_value),
                "raw_probability": float(raw),
                "calibrated_probability": float(calibrated),
                "decision_threshold": DECISION_THRESHOLD,
                "severity_supported": False,
                "clinical_diagnosis": False,
            }
        )

    return results
