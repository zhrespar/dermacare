"""CV analysis service: quality gate -> 3 task models -> region mapping -> triage.

Backends:
  mock  -> labelled placeholder models (is_mock=True). Default.
  torch -> the team's trained research models (app/services/analysis/real.py).
"""

from __future__ import annotations

from app.schemas.analysis import AnalysisResponse
from app.services.analysis.mock import DISCLAIMER, basic_quality_check, run_mock_analysis


class AnalysisBackendUnavailable(RuntimeError):
    pass


def run_analysis(data: bytes, backend: str) -> AnalysisResponse:
    if backend == "mock":
        return run_mock_analysis(data)
    if backend == "torch":
        from app.core.config import get_settings
        from app.services.analysis.real import models_available, run_real_analysis

        models_dir = get_settings().models_dir
        missing = [k for k, ok in models_available(models_dir).items() if not ok]
        if missing:
            raise AnalysisBackendUnavailable(f"model weights missing in {models_dir}: {', '.join(missing)}")
        try:
            return run_real_analysis(data, models_dir)
        except ImportError as e:  # torch stack not installed in this environment
            raise AnalysisBackendUnavailable(f"ML stack not installed: {e.name}") from e
    raise AnalysisBackendUnavailable(f"unknown analysis backend '{backend}'")


__all__ = ["DISCLAIMER", "AnalysisBackendUnavailable", "basic_quality_check", "run_analysis"]
