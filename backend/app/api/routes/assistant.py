from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import DB, OptionalUser, ensure_knowledge, get_llm_provider, get_retriever
from app.api.routes.account import latest_profile
from app.api.routes.explanations import record_call
from app.core.config import get_settings
from app.schemas.assistant import AssistantRequest, AssistantResponse
from app.schemas.explanation import ExplanationResponse
from app.services.llm import LLMProvider
from app.services.llm.assistant import ask
from app.services.rag import Retriever

router = APIRouter(prefix="/assistant", tags=["assistant"])


def _profile_context(db, user) -> str | None:
    p = latest_profile(db, user) if user else None
    if p is None:
        return None
    parts = {
        "skin_type": p.skin_type,
        "sensitivity": p.sensitivity,
        "goals": p.goals,
        "avoid_ingredients": (p.allergies or []) + (p.avoid_ingredients or []),
    }
    return "; ".join(f"{k}={v}" for k, v in parts.items() if v)


@router.post("/ask", response_model=AssistantResponse)
def ask_assistant(
    req: AssistantRequest,
    db: DB,
    user: OptionalUser,
    retriever: Annotated[Retriever, Depends(get_retriever)],
    provider: Annotated[LLMProvider, Depends(get_llm_provider)],
) -> AssistantResponse:
    """Cosmetic Q&A grounded in verified catalog sources. Medical questions are refused."""
    ensure_knowledge(retriever, db)
    s = get_settings()
    ctx = _profile_context(db, user) if req.use_my_profile else None
    r = ask(req.question, retriever, provider, req.language, ctx, s.llm_max_output_tokens, s.llm_temperature)
    if r.provider != "none":
        record_call(
            db,
            ExplanationResponse(
                mode="llm_grounded" if r.mode == "llm_grounded" else "rule_template",
                text="",
                citations=[],
                provider=r.provider,
                model=r.model,
                rules_version="assistant",
                fallback_reason=r.fallback_reason,
                metrics=r.metrics,
                disclaimer="",
            ),
            purpose="assistant",
        )
    return r
