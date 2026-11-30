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
