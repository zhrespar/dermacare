import torch

from ml.inference.undereye_inference import (
    DECISION_THRESHOLD,
    predict_batch,
)


class DummyModel(torch.nn.Module):
    def __init__(self):

        super().__init__()

        self.anchor = torch.nn.Parameter(torch.zeros(1))

    def forward(self, x):

        values = torch.tensor([-4.0, 4.0], device=x.device)

        return values[: len(x)].reshape(-1, 1)


def test_frozen_calibrated_predictions():

    model = DummyModel()

    x = torch.zeros((2, 3, 224, 224), dtype=torch.float32)

    results = predict_batch(model, x, use_amp=False)

    assert len(results) == 2
    assert results[0]["prediction"] == 0
    assert results[1]["prediction"] == 1

    for result in results:
        assert result["decision_threshold"] == DECISION_THRESHOLD

        assert 0 <= result["calibrated_probability"] <= 1
