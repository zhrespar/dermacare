import os

os.environ.setdefault("ENVIRONMENT", "test")
# Unreachable DB on purpose: unit tests must not require PostgreSQL.
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
# Tests must not depend on a developer's local .env (real models, LLM keys).
for _k, _v in {
    "ANALYSIS_BACKEND": "mock",
    "LLM_PROVIDER": "disabled",
    "GEMINI_API_KEY": "",
    "LLM_MODEL": "",
    "OPENAI_API_KEY": "",
    "ANTHROPIC_API_KEY": "",
    "RAG_EMBEDDING_BACKEND": "hashing",
}.items():
    os.environ[_k] = _v

import pytest  # noqa: E402
from app.main import app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
