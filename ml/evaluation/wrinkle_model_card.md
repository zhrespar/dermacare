# DermaCare Wrinkle V1.0

## Model Identity

- Project: DermaCare AI
- Engineer: Parsa
- Module: 02 — Wrinkle Segmentation
- Version: 1.0
- Status: Selected research prototype
- Input: Single RGB facial image
- Native resolution: 1024 x 1024

## Architecture

1. Automatic facial region extraction using SegFormer.
2. Texture generation using pretrained U-Net Stage 1.
3. Facial ROI masking.
4. RGB and texture feature concatenation.
5. Binary wrinkle segmentation using U-Net Stage 2.
6. Foreground decision using the original argmax rule.

The selected U-Net weights originate from the
official FFHQ-Wrinkle research implementation.

## Dataset

FFHQ-Wrinkle with 1,000 manually annotated masks.

- Development training partition: 720 images.
- Development validation partition: 180 images.
- Official test partition: 100 images.

New fine-tuning experiments excluded the official test.

The membership of these images in the original
pretrained models' training datasets is not fully
established.

## Official Test Performance

| Metric | Result |
|---|---:|
| Macro Dice | 64.30913% |
| Micro Dice | 65.67734% |
| Macro IoU | 48.14887% |
| Macro clDice | 71.62479% |
| Precision | 67.41846% |
| Recall | 65.20586% |
| Pixel Accuracy | 99.56168% |
| Background-only Accuracy | 99.33994% |
| Mean inference latency | 348.64071 ms |

Dice bootstrap 95% interval: 62.15–66.25%.

Evaluation device: NVIDIA Tesla T4.

## Development Performance

Macro Dice: 72.12182%.

The development-to-test Dice decrease was approximately
7.81 percentage points.

## Model Selection

Four improvement experiments were performed:

- V2: threshold and test-time augmentation.
- V3: dual-architecture ensemble.
- V4: partial transfer learning.
- V5: progressive full-resolution transfer learning.

None satisfied all predefined acceptance criteria.

The original V1 pipeline was therefore retained.

The V3 ensemble achieved a positive exploratory
development improvement, but failed the required
minimum gain and increased inference latency.

## Intended Use

Research-oriented cosmetic wrinkle visualization
and support for non-diagnostic skincare analysis.

## Limitations

- Pixel accuracy is inflated by background dominance.
- Fine and low-contrast wrinkles remain challenging.
- Pretrained training independence is unresolved.
- Development sets were reused during model selection.
- Independent external validation is required.
- Mobile camera generalization has not been established.
- Clinical validity has not been established.
- Demographic fairness has not been established.
- Commercial rights require separate clearance.

## Safety

The model must not be represented as a diagnostic
medical device or as a validated dermatologist substitute.

## References

Official FFHQ-Wrinkle implementation:
https://github.com/labhai/ffhq-wrinkle-dataset

Original study:
https://arxiv.org/abs/2408.10060

Face parsing:
https://huggingface.co/jonathandinu/face-parsing