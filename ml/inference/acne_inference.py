"""Image-only acne grading. Research prototype, not clinical diagnosis."""

import argparse
import hashlib
import json
from pathlib import Path

import torch
from PIL import Image, ImageOps
from torchvision import transforms

from .acne_model import GlobalLocalAcneNet, OriginalCE

CLASSES = ["Mild", "Moderate", "Severe", "Very Severe"]
HASHES = {
    "v13": "d1c16ad02277a278548787eec892e3918d32cccfb3d86fe5cf700fa577e4525a",
    "ce": "e47400aa2efdba0b9e0a7b8b54b54015f40791bcac60b4ac289743a71bf669a8",
}
PREPROCESS = transforms.Compose(
    [
        transforms.Resize((224, 224), interpolation=transforms.InterpolationMode.BILINEAR),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)


class AcnePredictor:
    def __init__(self, checkpoint, variant="v13", device=None):
        if variant not in HASHES:
            raise ValueError("Unknown model variant")
        path = Path(checkpoint)
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest != HASHES[variant]:
            raise ValueError("Checkpoint SHA-256 mismatch")
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        self.variant = variant
        ckpt = torch.load(path, map_location="cpu", weights_only=True)
        if variant == "v13":
            self.model = GlobalLocalAcneNet(norm_name="local_norm", dropout=0.30)
            state = ckpt["model_state_dict"]
        else:
            self.model = OriginalCE()
            state = ckpt["model_state"]
        self.model.load_state_dict(state, strict=True)
        self.model.to(self.device).eval()

    @torch.inference_mode()
    def predict(self, image):
        x = PREPROCESS(ImageOps.exif_transpose(image).convert("RGB")).unsqueeze(0).to(self.device)
        p = self.model(x).float().softmax(dim=1)[0].cpu().tolist()
        idx = max(range(4), key=p.__getitem__)
        return {
            "model": self.variant,
            "class_id": idx,
            "severity": CLASSES[idx],
            "scores": dict(zip(CLASSES, p, strict=True)),
            "scores_calibrated": False,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--variant", choices=HASHES, default="v13")
    parser.add_argument("--device", default=None)
    args = parser.parse_args()
    predictor = AcnePredictor(args.checkpoint, args.variant, args.device)
    with Image.open(args.image) as image:
        print(json.dumps(predictor.predict(image), indent=2))


if __name__ == "__main__":
    main()
