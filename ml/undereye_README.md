# DermaCare AI - Under-Eye Detection

Research Release V1 | Engineer: Parsa

## Inference contract

The model expects a normalized float32 tensor
with shape [N, 3, 224, 224], produced by the
original verified research preprocessing module.

The checkpoint is stored separately in the
authorized project Drive.

Example:

```python
from undereye_model import load_model
from undereye_inference import predict_batch

model = load_model("convnext_tiny.pth", device="cpu")

# tensors must come from the verified preprocessing
results = predict_batch(model, tensors)
```

The verified research dataset adapter and archive CLI are retained in the private project release.

## Integration warning

Arbitrary smartphone selfies must not be fed
directly into this classifier without a validated
alignment and preprocessing adapter.

The calibrated probability is a model score
for Bags_Under_Eyes, not a severity percentage
or a clinically established probability.

The final research model must not be presented
as clinically validated.

## Repository policy

Do not commit model weights, CelebA images,
individual predictions, identity information,
private manifests, or internal Drive paths.
