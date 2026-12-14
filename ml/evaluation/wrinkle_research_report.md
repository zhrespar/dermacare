# DermaCare AI — Wrinkle Segmentation Research Report

**Engineer:** Parsa

**Module:** 02 — Wrinkle Segmentation

**Version:** V1.0

## Executive Summary

This research module provides automatic RGB-only facial
wrinkle segmentation using a pretrained two-stage U-Net
pipeline combined with SegFormer-based face parsing.

The selected model retains the official FFHQ-Wrinkle
U-Net checkpoint weights. DermaCare's contribution
includes the automatic ROI pipeline, systematic evaluation,
controlled optimization and software integration.

## Dataset and Evaluation

- Manual annotations: 1,000 images.
- Development training: 720 images.
- Development validation: 180 images.
- Official benchmark: 100 images.
- Original checkpoint training membership is unresolved.

## Research History

| Step | Research activity |
|---|---|
| 001 | Dataset discovery |
| 002 | Comprehensive mask exploratory analysis |
| 003 | RGB acquisition preflight |
| 004 | Verified RGB dataset acquisition |
| 005 | Literature benchmarking |
| 006 | Dataset quality and duplication audit |
| 007 | Locked data splits and balancing analysis |
| 008 | Official pretrained checkpoint audit |
| 009 | Strict model loading and inference |
| 010 | Comparative pretrained evaluation |
| 011 | Automatic face parsing and RGB-only inference |
| 012 | Official 100-image benchmark |
| 013 | Threshold and test-time augmentation |
| 014 | Dual-architecture ensemble |
| 015 | Partial decoder fine-tuning |
| 016 | Progressive full-resolution fine-tuning |
| 017 | Internal research archive and integrity checks |
| 018 | Standalone software export |

## Selected Model Results

| Metric | Official benchmark |
|---|---:|
| Macro Dice | 64.30913% |
| Macro IoU | 48.14887% |
| Macro clDice | 71.62479% |
| Precision | 67.41846% |
| Recall | 65.20586% |
| Pixel accuracy | 99.56168% |
| Background-only accuracy | 99.33994% |
| Mean T4 latency | 348.64071 ms |

Development validation Dice: 72.12182%.

## Optimization Results

The following experiments used a common 60-image
development selection subset.

| Candidate | Method | Dice | Accepted |
|---|---|---:|---|
| V1 | Frozen baseline | 71.95075% | Yes |
| V2 | Horizontal flip TTA | 72.15586% | No |
| V3 | U-Net and Swin ensemble | 72.54462% | No |
| V4 | Partial fine-tuning | 72.04434% | No |
| V5 | Progressive fine-tuning, V1 restored | 71.95075% | No |

The V3 candidate improved development Dice by 0.5939
percentage points but failed the predefined minimum
gain criterion and increased inference latency.

The V5 experiment completed 11 epochs. No trained
checkpoint exceeded the initial calibration Dice.

The original V1 pipeline was therefore retained.

## Reproducibility

The internal research archive contains the complete
available STEP 001-016 output directories, original
notebook, model files and SHA-256 integrity records.

The public software export intentionally excludes
facial images, individual dataset identifiers, model
weights and unrestricted notebook outputs.

## Limitations

Pixel accuracy is not the primary performance metric
because most pixels belong to the background.

Development subsets were repeatedly evaluated.

No independent external validation, demographic
fairness validation or clinical validation has been
established.

CPU and GPU numerical equivalence has not yet been
demonstrated.

The standalone package requires a reproduction test
before deployment.

Commercial use and checkpoint redistribution require
appropriate licensing clearance.

## Attribution

FFHQ-Wrinkle:
https://github.com/labhai/ffhq-wrinkle-dataset

Official implementation commit:
aa3c66c819c91034c72b5272caece92de545257f

Original paper:
https://arxiv.org/abs/2408.10060

SegFormer face parser:
https://huggingface.co/jonathandinu/face-parsing
