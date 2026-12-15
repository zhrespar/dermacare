"""DermaCare AI - Under-Eye ConvNeXt-Tiny.

Research use only.
Engineer: Parsa.
"""

import hashlib
from pathlib import Path

import torch
from torch import nn
from torchvision.models import convnext_tiny

CHECKPOINT_SHA256 = "541159cb84ad857249009ae8084851263d362eb0435384c35d7c502e0cd04ec7"

PARAMETERS = 27820897


def file_sha256(path):

    h = hashlib.sha256()

    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024**2), b""):
            h.update(block)

    return h.hexdigest()


def build_model():

    model = convnext_tiny(weights=None)

    n = model.classifier[-1].in_features

    model.classifier[-1] = nn.Sequential(nn.Dropout(0.30), nn.Linear(n, 1))

    if sum(p.numel() for p in model.parameters()) != PARAMETERS:
        raise RuntimeError("Unexpected architecture parameter count.")

    return model


def load_model(checkpoint, device="cpu"):

    checkpoint = Path(checkpoint)

    if file_sha256(checkpoint) != CHECKPOINT_SHA256:
        raise ValueError("Checkpoint SHA256 mismatch.")

    model = build_model()

    state = torch.load(checkpoint, map_location="cpu", weights_only=True)

    model.load_state_dict(state, strict=True)

    model.requires_grad_(False)

    return model.to(device).eval()
