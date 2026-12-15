import threading
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.routes import account, analysis, assistant, explanations, health, recommendations, system
from app.core.config import get_settings


def _warm_up(models_dir: str) -> None:
    """Load the trained models once at startup so the first analysis is not slow."""
    try:
        from app.services.analysis.real import _load, models_available

        if all(models_available(models_dir).values()):
            _load(Path(models_dir))
    except Exception:  # warm-up is best effort; requests still load lazily
        pass


@asynccontextmanager
async def _lifespan(app: FastAPI):
    s = get_settings()
    if s.analysis_backend == "torch":
        threading.Thread(target=_warm_up, args=(s.models_dir,), daemon=True).start()
    yield


def create_app() -> FastAPI:
    s = get_settings()
    app = FastAPI(title=s.app_name, version=__version__, lifespan=_lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=s.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(account.router, prefix=s.api_v1_prefix)
    app.include_router(analysis.router, prefix=s.api_v1_prefix)
    app.include_router(recommendations.router, prefix=s.api_v1_prefix)
    app.include_router(explanations.router, prefix=s.api_v1_prefix)
    app.include_router(system.router, prefix=s.api_v1_prefix)
    app.include_router(assistant.router, prefix=s.api_v1_prefix)
    return app


app = create_app()
