#!/usr/bin/env bash
# Run the API locally with the real models (needs backend/.venv-ml and models_local/).
# Database comes from Docker:  docker compose up -d db
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
set -a; [ -f "$ROOT/.env" ] && . "$ROOT/.env"; set +a
cd "$ROOT/backend"
export PYTHONPATH="$ROOT/backend:$ROOT"
PY="${PY:-$ROOT/backend/.venv-ml/bin/python}"
"$PY" -m alembic upgrade head
exec "$PY" -m uvicorn app.main:app --host 0.0.0.0 --port "${LOCAL_API_PORT:-8080}"
