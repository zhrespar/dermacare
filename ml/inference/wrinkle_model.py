"""
DermaCare AI | Wrinkle Segmentation V1.0

Engineer: Parsa

Strict loading of approved local research checkpoints.
Third-party model weights are not included.
"""

import hashlib
import importlib
import subprocess
import sys
from pathlib import Path

import torch
from PIL import Image
from transformers import (
    SegformerForSemanticSegmentation,
    SegformerImageProcessor,
)

OFFICIAL_COMMIT = (
    "aa3c66c819c91034c72b5272caece92de545257f"
)

EXPECTED_STATES = {

    "unet_stage1":
        "91abdca13a7b1ae1ebebf4f0fc9ca8fd6fc9dc328034377d6de326364becdbd6",

    "unet_stage2":
        "0702d4869a7d4a19ea0eccc4bc84a8b344228547cc284c670dd17c172062c7cb",

    "segformer":
        "58d6a8a360ec550d9aeb93ae9e97154831d8a51e82b8dc043523e7f52755a327"
}

EXPECTED_FILES = {
    "01_Models/UNet/stage1_unet.pth": (
        "d85ce197e0b2e649545a45f514593b58e497ace229951fef5aba9689aa3d6197"
    ),
    "01_Models/UNet/stage2_unet.pth": (
        "883034b3e0726dcdae946c312106dfde1d354ea5455fa21cba045a73058f4a25"
    ),
    "01_Models/SegFormer/config.json": (
        "5a8e34432d819bf092e7be9a62ef1696ccd66282c6ea766ee43c0840eaf957ef"
    ),
    "01_Models/SegFormer/model.safetensors": (
        "c2bec795a8c243db71bd95be538fd62559003566466c71237e45c99b920f4b62"
    ),
    "01_Models/SegFormer/preprocessor_config.json": (
        "6073ac6a37530ed2a19443d6a748f5579887b3ae48f6730073954b0b38cf3fd6"
    ),
}


def sha256_file(path):

    digest = hashlib.sha256()

    with open(path, "rb") as file:

        for chunk in iter(
            lambda: file.read(8 * 1024**2), b""
        ):

            digest.update(chunk)

    return digest.hexdigest()


def resolve_device(device="auto"):

    if device == "auto":

        device = (
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

    selected = torch.device(device)

    if selected.type not in {"cpu", "cuda"}:

        raise ValueError(
            "Only CPU and CUDA devices are supported."
        )

    if selected.type == "cuda":

        if not torch.cuda.is_available():

            raise RuntimeError(
                "CUDA was requested but is unavailable."
            )

    return selected


def verify_model_files(release_dir):

    release_dir = Path(release_dir).resolve()

    for relative, expected in EXPECTED_FILES.items():

        path = release_dir / relative

        if not path.is_file():

            raise FileNotFoundError(path)

        if sha256_file(path) != expected:

            raise RuntimeError(
                f"Checkpoint integrity failure: {relative}"
            )


def import_official_unet(source_dir):

    source_dir = Path(source_dir).resolve()

    if not source_dir.is_dir():

        raise FileNotFoundError(source_dir)

    commit = subprocess.check_output(

        [
            "git", "-C", str(source_dir),
            "rev-parse", "HEAD"
        ],

        text=True

    ).strip()

    if commit != OFFICIAL_COMMIT:

        raise RuntimeError(
            "Incorrect official repository commit."
        )

    status = subprocess.check_output(

        [
            "git", "-C", str(source_dir),
            "status", "--porcelain"
        ],

        text=True

    ).strip()

    if status:

        raise RuntimeError(
            "Official source repository contains local changes."
        )

    # Reject accidental reuse of an unrelated unet package.

    for name, module in list(sys.modules.items()):

        if name == "unet" or name.startswith("unet."):

            module_file = getattr(module, "__file__", None)

            if module_file is not None:

                location = Path(module_file).resolve()

                if not location.is_relative_to(source_dir):

                    raise RuntimeError(
                        "Conflicting unet package already imported."
                    )

    sys.path.insert(0, str(source_dir))

    try:

        module = importlib.import_module(
            "unet.unet_model"
        )

        location = Path(module.__file__).resolve()

        if not location.is_relative_to(source_dir):

            raise RuntimeError(
                "Unexpected U-Net source location."
            )

        return module.UNet

    finally:

        sys.path.remove(str(source_dir))


def load_unet(checkpoint_path, stage, unet_class, device):

    if stage not in (1, 2):

        raise ValueError("Stage must be 1 or 2.")

    model = unet_class(

        n_channels=3 if stage == 1 else 4,

        n_classes=1 if stage == 1 else 2,

        bilinear=True
    )

    checkpoint = torch.load(

        checkpoint_path,

        map_location="cpu",

        weights_only=True
    )

    if "model" not in checkpoint:

        raise RuntimeError(
            "Missing model state in checkpoint."
        )

    state = {}

    for key, value in checkpoint["model"].items():

        normalized = key.removeprefix("module.")

        if normalized in state:

            raise RuntimeError(
                "Duplicate checkpoint parameter."
            )

        if not isinstance(value, torch.Tensor):

            raise TypeError(
                f"Invalid checkpoint tensor: {key}"
            )

        if not torch.isfinite(value).all().item():

            raise RuntimeError(
                f"Non-finite checkpoint tensor: {key}"
            )

        state[normalized] = value

    model.load_state_dict(state, strict=True)

    model.eval()
    model.requires_grad_(False)

    return model.to(device)


def load_components(
    release_dir,
    official_source_dir,
    device="auto"
):

    release_dir = Path(release_dir).resolve()

    device = resolve_device(device)

    verify_model_files(release_dir)

    unet_class = import_official_unet(
        official_source_dir
    )

    stage1 = load_unet(

        release_dir / "01_Models/UNet/stage1_unet.pth",

        stage=1,

        unet_class=unet_class,

        device=device
    )

    stage2 = load_unet(

        release_dir / "01_Models/UNet/stage2_unet.pth",

        stage=2,

        unet_class=unet_class,

        device=device
    )

    processor = SegformerImageProcessor(

        do_resize=True,

        size={"height": 512, "width": 512},

        resample=Image.Resampling.BILINEAR,

        do_rescale=True,

        rescale_factor=1.0/255.0,

        do_normalize=True,

        image_mean=[0.485, 0.456, 0.406],

        image_std=[0.229, 0.224, 0.225],

        do_reduce_labels=False
    )

    parser = (
        SegformerForSemanticSegmentation
        .from_pretrained(

            release_dir / "01_Models/SegFormer",

            local_files_only=True,

            use_safetensors=True
        )
    )

    if parser.config.id2label.get(1) != "skin":

        raise RuntimeError(
            "Unexpected SegFormer skin label."
        )

    if parser.config.id2label.get(2) != "nose":

        raise RuntimeError(
            "Unexpected SegFormer nose label."
        )

    parser.eval()
    parser.requires_grad_(False)
    parser.to(device)

    return {

        "stage1": stage1,

        "stage2": stage2,

        "parser": parser,

        "processor": processor,

        "device": device
    }
