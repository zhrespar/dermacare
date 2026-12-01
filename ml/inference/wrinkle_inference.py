"""
DermaCare AI | RGB-only facial wrinkle segmentation.

Engineer: Parsa
Version: 1.0

Research prototype; not a medical diagnosis system.
"""

import time

from contextlib import nullcontext

import numpy as np

from PIL import Image

import torch

import torch.nn.functional as F

from .wrinkle_model import load_components


class WrinklePredictor:

    VERSION = "1.0"

    FACE_IDS = (1, 2)

    RESOLUTION = (1024, 1024)

    def __init__(
        self,
        release_dir,
        official_source_dir,
        device="auto"
    ):

        components = load_components(

            release_dir=release_dir,

            official_source_dir=official_source_dir,

            device=device
        )

        self.stage1 = components["stage1"]

        self.stage2 = components["stage2"]

        self.parser = components["parser"]

        self.processor = components["processor"]

        self.device = components["device"]

    def _synchronize(self):

        if self.device.type == "cuda":

            torch.cuda.synchronize(self.device)

    def _autocast(self):

        if self.device.type == "cuda":

            return torch.autocast(

                device_type="cuda",

                dtype=torch.float16
            )

        return nullcontext()

    @torch.inference_mode()
    def automatic_face_roi(self, rgb):

        inputs = self.processor(

            images=Image.fromarray(rgb),

            return_tensors="pt"
        )

        inputs = {

            key: value.to(self.device)

            for key, value in inputs.items()
        }

        output = self.parser(**inputs)

        logits = F.interpolate(

            output.logits.float(),

            size=rgb.shape[:2],

            mode="bilinear",

            align_corners=False
        )

        classes = logits.argmax(dim=1)[0]

        roi = torch.zeros_like(

            classes,

            dtype=torch.bool
        )

        for class_id in self.FACE_IDS:

            roi |= classes == class_id

        return roi.cpu().numpy()

    @staticmethod
    def validate_rgb(rgb):

        if not isinstance(rgb, np.ndarray):

            raise TypeError(
                "Input must be a NumPy RGB array."
            )

        if rgb.shape != (1024, 1024, 3):

            raise ValueError(
                "V1 expects an aligned 1024x1024 RGB image."
            )

        if rgb.dtype != np.uint8:

            raise ValueError(
                "RGB input must use uint8 values."
            )

        return np.ascontiguousarray(rgb)

    @torch.inference_mode()
    def predict(self, rgb):

        rgb = self.validate_rgb(rgb)

        self._synchronize()

        if self.device.type == "cuda":

            torch.cuda.reset_peak_memory_stats(
                self.device
            )

        start = time.perf_counter()

        # Preserve the verified original parsing logic.

        roi = self.automatic_face_roi(rgb)

        if not roi.any():

            raise RuntimeError(
                "Automatic parser produced an empty face ROI."
            )

        self._synchronize()

        parsing_seconds = (
            time.perf_counter() - start
        )

        x = torch.from_numpy(

            rgb.copy()

        ).permute(2, 0, 1).unsqueeze(0)

        x = x.float().to(self.device)

        x = x / 127.5 - 1.0

        roi_tensor = torch.from_numpy(
            roi
        ).to(self.device)

        # Stage 1: Generate texture from raw RGB.

        with self._autocast():

            texture = self.stage1(x).float()

        if texture.shape != (1, 1, 1024, 1024):

            raise RuntimeError(
                "Invalid Stage 1 texture shape."
            )

        if not torch.isfinite(texture).all().item():

            raise RuntimeError(
                "Non-finite Stage 1 output."
            )

        texture = texture.clamp(-1.0, 1.0)

        # Mask both inputs outside the automatically
        # predicted skin and nose region.

        masked_rgb = x.masked_fill(

            ~roi_tensor[None, None],

            -1.0
        )

        masked_texture = texture.masked_fill(

            ~roi_tensor[None, None],

            -1.0
        )

        combined = torch.cat(

            [masked_rgb, masked_texture],

            dim=1
        )

        if combined.shape != (1, 4, 1024, 1024):

            raise RuntimeError(
                "Invalid Stage 2 input shape."
            )

        # Stage 2: Binary wrinkle segmentation.

        with self._autocast():

            logits = self.stage2(combined).float()

        if logits.shape != (1, 2, 1024, 1024):

            raise RuntimeError(
                "Invalid Stage 2 output shape."
            )

        if not torch.isfinite(logits).all().item():

            raise RuntimeError(
                "Non-finite Stage 2 output."
            )

        # Preserve original argmax.
        # No TTA, threshold optimization, output
        # masking or morphological postprocessing.

        prediction = (

            logits.argmax(dim=1)[0]

            .cpu()

            .numpy()

            .astype(bool)
        )

        probability = (

            logits.softmax(dim=1)[0, 1]

            .cpu()

            .numpy()
        )

        texture_map = (

            texture[0, 0].cpu().numpy()
        )

        self._synchronize()

        elapsed = time.perf_counter() - start

        peak_gpu_gib = None

        if self.device.type == "cuda":

            peak_gpu_gib = (

                torch.cuda.max_memory_allocated(
                    self.device
                ) / 1024**3
            )

        roi_pixels = int(roi.sum())

        wrinkle_pixels = int(prediction.sum())

        wrinkle_pixels_inside_roi = int(

            (prediction & roi).sum()
        )

        # Descriptive image measurements only.
        # Coverage is not a clinical severity score.

        measurements = {

            "image_pixels": int(prediction.size),

            "face_roi_pixels": roi_pixels,

            "wrinkle_pixels": wrinkle_pixels,

            "wrinkle_pixels_inside_roi":
                wrinkle_pixels_inside_roi,

            "wrinkle_pixels_outside_roi":
                wrinkle_pixels-wrinkle_pixels_inside_roi,

            "image_coverage_pct":

                100.0*wrinkle_pixels
                / prediction.size,

            "roi_coverage_pct":

                100.0*wrinkle_pixels_inside_roi
                / roi_pixels
        }

        return {

            "model_version": self.VERSION,

            "prediction": prediction,

            "probability": probability,

            "roi": roi,

            "texture": texture_map,

            "measurements": measurements,

            "parsing_seconds": parsing_seconds,

            "total_inference_seconds": elapsed,

            "peak_gpu_gib": peak_gpu_gib,

            "device": str(self.device)
        }

    def predict_file(self, image_path):

        with Image.open(image_path) as image:

            rgb = np.array(

                image.convert("RGB"),

                dtype=np.uint8
            )

        return self.predict(rgb)


def create_overlay(rgb, mask, alpha=0.55):

    rgb = WrinklePredictor.validate_rgb(rgb)

    mask = np.asarray(mask, dtype=bool)

    if mask.shape != rgb.shape[:2]:

        raise ValueError("Invalid mask shape.")

    if not 0.0 <= alpha <= 1.0:

        raise ValueError("Alpha must be between 0 and 1.")

    overlay = rgb.astype(np.float32).copy()

    highlight = np.array(

        [255, 60, 60],

        dtype=np.float32
    )

    overlay[mask] = (

        (1.0-alpha)*overlay[mask]

        + alpha*highlight
    )

    return np.clip(

        overlay, 0, 255

    ).astype(np.uint8)
