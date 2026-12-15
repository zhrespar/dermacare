> **Verification status:** Research software export.
> Standalone CUDA reproduction and runtime unit tests
> are pending. This is not a production-validated release.
> See WRINKLE_RESEARCH_CHECKPOINT.md.

# DermaCare AI — Wrinkle Module V1.0

Engineer: Parsa

## Architecture

RGB image
    -> SegFormer automatic face parsing
    -> U-Net Stage 1 texture generation
    -> ROI-masked RGB and texture concatenation
    -> U-Net Stage 2 segmentation
    -> Wrinkle mask and probability map

## Setup

Install an appropriate PyTorch build for the target
hardware, then install the additional dependencies:

```bash
pip install -r ml/wrinkle_requirements.txt
```

Obtain the authorized official model source:

```bash
git clone https://github.com/labhai/ffhq-wrinkle-dataset.git
git -C ffhq-wrinkle-dataset checkout --detach aa3c66c819c91034c72b5272caece92de545257f
```

The official source and checkpoint terms must be
reviewed before use.

Model weights are not included in this repository.

The model loader expects an authorized local release
directory with the following structure:

```text
FINAL_RELEASE_V1/
    01_Models/
        UNet/
            stage1_unet.pth
            stage2_unet.pth
        SegFormer/
            config.json
            model.safetensors
            preprocessor_config.json
```

All five component files are checked against their
expected SHA-256 digests.

## Python API

```python
from ml.inference.wrinkle_inference import WrinklePredictor

predictor = WrinklePredictor(
    release_dir="/path/to/authorized/FINAL_RELEASE_V1",
    official_source_dir="/path/to/ffhq-wrinkle-dataset",
    device="auto"
)

result = predictor.predict_file(
    "/path/to/aligned_rgb_image.png"
)

print(result["measurements"])
```

## Command Line

```bash
python -m ml.inference.wrinkle_cli     --image face.png     --release-dir /path/to/authorized/FINAL_RELEASE_V1     --official-source-dir /path/to/ffhq-wrinkle-dataset     --output-dir results     --device auto
```

## Input Contract

- RGB uint8 image.
- Shape: 1024 x 1024 x 3.
- The original benchmark used aligned FFHQ portraits.
- Arbitrary mobile camera alignment and quality control
  are not yet implemented.

## Output Contract

- Binary wrinkle mask.
- Foreground probability map.
- Automatically predicted face ROI.
- Generated texture map.
- Image and ROI coverage measurements.
- Inference latency.
- GPU peak memory when applicable.

Coverage measurements must not be interpreted as
clinically validated wrinkle severity scores.

## Testing

```bash
python -m unittest discover -s ml/tests     -p test_wrinkle_inference.py
```

The standalone implementation must pass reproduction
testing before integration into the production backend.

CUDA inference uses FP16 autocast. CPU inference uses
FP32. Identical predictions across devices are not
guaranteed.

## Research and licensing

See the model card, research report and licensing notes.

This package is intended for authorized research use.
Commercial deployment and clinical claims are not
supported without further validation and clearance.
