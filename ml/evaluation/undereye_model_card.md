# DermaCare AI - Under-Eye Detection V1

**Engineer:** Parsa

## Model

- Architecture: ConvNeXt-Tiny
- Parameters: 27,820,897
- Task: Binary classification
- Target attribute: Bags_Under_Eyes
- Input: Verified normalized RGB tensor, 224 x 224
- Dataset: CelebA, Clean V2 protocol
- Training images: 161,750
- Model-selection images: 9,857
- Calibration images: 9,658
- Official test images: 19,962
- Official test identities: 1,000

## Final official test performance

| Metric | Result |
|---|---:|
| Accuracy | 85.5976% |
| Macro F1 | 78.3022% |
| Positive F1 | 65.7208% |
| Recall | 68.1335% |
| Precision | 63.4731% |
| Specificity | 90.0358% |
| Balanced Accuracy | 79.0847% |
| ROC-AUC | 90.8205% |
| Average Precision | 69.2183% |
| Brier Score | 0.096237 |
| Log Loss | 0.299063 |
| ECE | 0.018517 |

## Confusion matrix

- True negatives: 14,331
- False positives: 1,586
- False negatives: 1,289
- True positives: 2,756

## Frozen calibration

Platt Scaling:

p = sigmoid(0.8422601896711568 * logit
            - 0.5856694418180198)

Decision threshold: 0.38

The threshold was selected before official test
inference and was not modified using test results.

## Research history

The project investigated CNN architectures,
global-local fusion, DINOv2 features, ensembles,
test-time augmentation, identity-grouped
out-of-fold predictions, Confident Learning,
and noise-aware sample weighting.

The final selected model is the original
STEP017 clean ConvNeXt-Tiny checkpoint.

The final noise-aware training experiment did
not meet the predetermined promotion gate.

No automatic label changes were applied.

## Intended use

Research evaluation of the visible under-eye bags
attribute in aligned face images.

## Limitations

- Not a medical diagnosis system.
- Not a validated dark-circle detector.
- Not a severity measurement system.
- The 95% accuracy research target was not met.
- Manual label adjudication was deferred.
- Cleanlab candidates are not confirmed errors.
- All possible near-duplicates are not ruled out.
- Official test pixels were previously used for
  label-blind duplicate auditing.
- Potential generic pretraining overlap is unresolved.
- Demographic and image-condition performance
  disparities require additional validation.
- Standalone arbitrary-selfie preprocessing is
  not yet validated.
- Clinical validation is pending.
- Commercial dataset permissions are not cleared.

## Release status

Research Release V1.

The classifier and decision threshold are frozen.
Model weights and original research artifacts
remain in the authorized project workspace.
