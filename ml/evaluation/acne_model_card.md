# Acne grading — research prototype v1

Engineer: Parsa. Primary: V13 Global-Local ConvNeXt-Tiny; alternative: CE ConvNeXt-Tiny. Four ordinal classes: Mild, Moderate, Severe, Very Severe. RGB input resized to 224 × 224, ImageNet normalization.

| Model | Internal accuracy | Macro F1 | Correct |
|---|---:|---:|---:|
| V13 | 84.14% | 82.32% | 122/145 |
| CE | 82.76% | 82.98% | 120/145 |

Step 195-B reproduced all 145 historical predictions for each model. The split was repeatedly used in development; no independent test or clinical validation is claimed. Exact duplicate checks do not establish patient-level independence. Severe and Very Severe recalls are imperfect. Softmax scores are not calibrated confidence. Not a diagnosis or treatment recommendation.

## Run inference

Use Python 3.11+ and install `ml/acne_requirements.txt` in an appropriate PyTorch CPU/CUDA environment. From repository root:

```bash
python -m ml.inference.acne_inference --checkpoint /local/path/best_internal_accuracy.pt --image /local/path/image.jpg --variant v13
```

For CE use `--variant ce` and its `best_internal_macro_f1.pt` checkpoint. Model weights are not included; obtain authorized access from the project team. The loader verifies the original SHA-256 hashes. Do not publish datasets, patient images, credentials or private storage links.

The selected research notebook preserves relevant training and verification source, but is not an end-to-end run-all notebook. Existing project interfaces and backend are unchanged. The extracted package requires a smoke test with the original weights before integration.


---

## Final Held-Out Evaluation Supplement

Engineer: Parsa

### Frozen primary model

- Architecture: V13 Global-Local Attention
- Parameters: 28,495,722
- Internal training images: 820
- Internal validation images: 145
- Official ACNE04 fold: 0
- Original official test images: 292
- Primary hash-screened test images: 275

### Primary final test results

| Metric | Value |
|---|---:|
| Accuracy | 77.0909% |
| Macro F1 | 75.5328% |
| Weighted F1 | 77.0621% |
| Macro Precision | 78.4756% |
| Macro Recall | 73.3182% |
| Balanced Accuracy | 73.3182% |
| Quadratic Weighted Kappa | 0.860403 |
| Mean Absolute Grade Error | 0.229091 |
| Within-One-Grade Accuracy | 100% |
| Major Grade Errors | 0 |

Accuracy 95% image-level bootstrap CI:
72.00% to 81.83%.

Macro F1 95% image-level bootstrap CI:
68.89% to 81.20%.

### Class-level performance

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Mild | 78.57% | 80.21% | 79.38% | 96 |
| Moderate | 75.59% | 80.00% | 77.73% | 120 |
| Severe | 64.29% | 58.06% | 61.02% | 31 |
| Very Severe | 95.45% | 75.00% | 84.00% | 28 |

### Dual-label evaluation

| Subset | Label convention | Accuracy | Macro F1 |
|---|---|---:|---:|
| Primary 275 | Historical filename | 77.09% | 75.53% |
| Primary 275 | Manifest column 1 | 77.45% | 76.70% |
| Official 292 | Historical filename | 76.37% | 74.41% |
| Official 292 | Manifest column 1 | 76.71% | 75.56% |

The primary result remains the predeclared
historical filename label evaluation.

### Leakage analysis

- All 1,457 images audited.
- 12 official test images had exact trainval overlap.
- 11 overlapped with internal training images.
- 19 perceptual near-duplicate candidate pairs.
- 17 test images excluded from the primary evaluation.
- 275 images retained in the hash-screened subset.

The original official benchmark is reported only
as a secondary comparison with known overlap.

### Limitations

- Patient-level independence is not established.
- The hash protocol cannot rule out all visual duplicates.
- Perceptual hash matches are provisional candidates.
- Manifest label semantics require documentation confirmation.
- 27 development label disagreements were observed.
- 9 primary test label disagreements were observed.
- Severe-class recall remains limited.
- Model probabilities are not calibrated.
- Clinical validation remains pending.
- Commercial clearance has not been obtained.
- The 95% accuracy research target was not achieved.

### Final research status

The primary model is frozen.
No additional training was performed.
No test-driven tuning or model selection was performed.
Historical validation predictions reproduced 145/145.

This supplement supersedes the earlier evaluation
status without changing historical validation metrics
or model weights.

Research release only; not a clinical diagnosis system.


### Research notebook and CI

The historical notebook contains session-dependent research cells. It is not a verified standalone training pipeline. Notebook-specific lint exceptions cover E402, F811 and F821 only. Production inference sources retain normal lint checks.
