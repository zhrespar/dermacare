"""
Command-line interface for DermaCare Wrinkle V1.0.
"""

import argparse
import json

from pathlib import Path

import numpy as np

from PIL import Image

from .wrinkle_inference import (

    WrinklePredictor,

    create_overlay
)


def main():

    parser = argparse.ArgumentParser(

        description="DermaCare AI wrinkle segmentation"
    )

    parser.add_argument(
        "--image",
        required=True
    )

    parser.add_argument(
        "--release-dir",
        required=True
    )

    parser.add_argument(
        "--official-source-dir",
        required=True
    )

    parser.add_argument(
        "--output-dir",
        required=True
    )

    parser.add_argument(

        "--device",

        choices=["auto", "cpu", "cuda"],

        default="auto"
    )

    args = parser.parse_args()

    output = Path(args.output_dir)

    output.mkdir(
        parents=True,
        exist_ok=False
    )

    predictor = WrinklePredictor(

        release_dir=args.release_dir,

        official_source_dir=args.official_source_dir,

        device=args.device
    )

    with Image.open(args.image) as image:

        rgb = np.array(

            image.convert("RGB"),

            dtype=np.uint8
        )

    result = predictor.predict(rgb)

    Image.fromarray(

        result["prediction"].astype(np.uint8)*255

    ).save(output / "wrinkle_mask.png")

    Image.fromarray(

        result["roi"].astype(np.uint8)*255

    ).save(output / "face_roi.png")

    Image.fromarray(

        create_overlay(

            rgb,

            result["prediction"]
        )

    ).save(output / "wrinkle_overlay.png")

    np.save(

        output / "wrinkle_probability.npy",

        result["probability"],

        allow_pickle=False
    )

    report = {

        key: value

        for key, value in result.items()

        if not isinstance(value, np.ndarray)
    }

    (output / "result.json").write_text(

        json.dumps(report, indent=4),

        encoding="utf-8"
    )

    print(json.dumps(report, indent=4))


if __name__ == "__main__":

    main()
