# DERMACARE AI — WRINKLE V2 RESEARCH ROADMAP

Engineer: Parsa

Status: PAUSED — planned future research.

## Research Objective

Expand the wrinkle segmentation training dataset
using weak supervision, semi-supervised learning,
pseudo-labeling and human-in-the-loop annotation.

The frozen V1 model and all historical experiments
must remain unchanged.

## Available Dataset Resources

- Original FFHQ metadata: 70,000 images.
- Weak wrinkle texture maps: 50,000 images.
- Manual wrinkle masks: 1,000 images.
- Manual training partition: 720 images.
- Development validation partition: 180 images.
- Official benchmark partition: 100 images.

The 50,000 weakly annotated images are part of the
70,000-image FFHQ collection.

The 1,000 manually annotated images overlap the
weak annotation collection.

The complete RGB collection has not been downloaded.

## Authorized Potential Training Pools

- Weak annotation pool after excluding existing
  validation and official test IDs: 49,720 images.

- New RGB images without existing manual annotations:
  up to 69,000 candidate images.

Actual eligibility depends on quality checks,
duplicate screening, licensing and dataset integrity.

## V1 Baseline

Selected architecture:

SegFormer + Texture-Guided Two-Stage U-Net.

Official test metrics:

- Macro Dice: 64.30913%.
- Macro IoU: 48.14887%.
- Macro clDice: 71.62479%.
- Pixel accuracy: 99.56168%.

Development Dice: 72.12182%.

The original pretrained U-Net weights were retained.

## Planned V2 Experiments

STEP 022:
Large-scale FFHQ metadata and dataset inventory.

STEP 023:
Leakage prevention, duplicate screening,
license review and locked candidate manifests.

STEP 024:
U-Net and SwinUNETR teacher preparation.

STEP 025:
Teacher prediction quality assessment using
authorized manually annotated development data.

STEP 026:
Confidence calibration, uncertainty analysis
and pseudo-label acceptance protocol.

STEP 027:
Verified acquisition of the first 1,000
previously unlabeled RGB images.

STEP 028:
Pilot pseudo-label generation.

STEP 029:
Foreground quality, teacher agreement,
density distribution and visual audit.

STEP 030:
Controlled semi-supervised student training.

STEP 031:
Conditional expansion to 5,000 images.

STEP 032:
Conditional expansion to 10,000-20,000 images.

STEP 033:
Large-scale weak texture supervision.

STEP 034:
Active learning and human-assisted correction.

STEP 035:
Final model selection and independent evaluation.

## Candidate Research Methods

- Dual-teacher pseudo-labeling.
- Confidence-aware semi-supervised learning.
- Uncertainty-aware pixel filtering.
- Mean Teacher.
- UniMatch V2.
- Texture-guided weak supervision.
- Active Learning.
- Human-in-the-loop annotation.
- Self-supervised representation learning.

These are proposed methods, not completed experiments.

## Data Safety and Scientific Rules

1. Preserve the frozen V1 release.
2. Exclude validation and official benchmark IDs
   from new training and pseudo-label datasets.
3. Screen duplicates and near-duplicates.
4. Maintain manual annotation provenance.
5. Do not describe AI-generated masks as manual labels.
6. Preserve the influence of trusted manual labels.
7. Do not use the existing official test for tuning.
8. Obtain a fresh independent evaluation dataset.
9. Expand only after the pilot demonstrates benefit.
10. Review image, dataset and model licensing.

## Research Targets

Exploratory future Dice targets:

- Initial improvement target: 67%.
- Strong improvement target: 70%.
- Ambitious improvement target: 75%.

These are research objectives, not measured results
or guaranteed performance.

Any improvement claim requires a fair comparison
on the same independent evaluation dataset.

## References

FFHQ-Wrinkle:
https://github.com/labhai/ffhq-wrinkle-dataset

Original research:
https://arxiv.org/abs/2408.10060

FFHQ:
https://github.com/NVlabs/ffhq-dataset

## Resume Instruction

Complete pending STEP 019 GPU reproduction when
CUDA hardware becomes available.

Resume V2 research at STEP 022 using the locked
V1 baseline and original dataset records.
