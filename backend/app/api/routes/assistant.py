from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.api.deps import DB, OptionalUser, ensure_knowledge, get_llm_provider, get_retriever
from app.api.routes.account import latest_profile
from app.api.routes.explanations import record_call
from app.core.config import get_settings
from app.models.entities import Analysis, Product, Recommendation
from app.schemas.assistant import AssistantRequest, AssistantResponse
from app.schemas.explanation import ExplanationResponse
from app.services.llm import LLMProvider
from app.services.llm.assistant import UserState, ask
from app.services.rag import Retriever

router = APIRouter(prefix="/assistant", tags=["assistant"])


def _user_state(db, user) -> UserState:
    st = UserState()
    p = latest_profile(db, user)
    if p is not None and p.skin_type:
        parts = {
            "skin_type": p.skin_type,
            "sensitivity": p.sensitivity,
            "goals": p.goals,
            "avoid": (p.allergies or []) + (p.avoid_ingredients or []) + (p.past_reaction_ingredients or []),
        }
        st.profile = "; ".join(f"{k}={v}" for k, v in parts.items() if v)
    a = db.scalar(
        select(Analysis).where(Analysis.user_id == user.id).order_by(Analysis.created_at.desc()).limit(1)
    )
    if a is not None and (a.triage or {}).get("action") != "retake":
        sc = (a.triage or {}).get("scores") or {}
        st.analysis = ", ".join(f"{k} {v}/100" for k, v in sc.items()) or (a.triage or {}).get("action")
    r = db.scalar(
        select(Recommendation)
        .where(Recommendation.user_id == user.id)
        .order_by(Recommendation.created_at.desc())
        .limit(1)
    )
    if r is not None:
        for it in sorted(r.items, key=lambda i: (i.routine_slot, i.step_order)):
            prod = db.get(Product, it.product_id)
            if prod is not None:
                st.routine.append(f"{it.routine_slot} {it.step_order}: {prod.brand} {prod.name}")
    return st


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
    if not req.use_my_profile:
        state = None
    else:
        state = _user_state(db, user) if user is not None else UserState()
    r = ask(
        req.question,
        retriever,
        provider,
        req.language,
        None,
        s.llm_max_output_tokens,
        s.llm_temperature,
        history=req.history,
        state=state,
    )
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
