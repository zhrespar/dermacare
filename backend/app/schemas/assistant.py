from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.explanation import CitationOut, ExplanationMetrics


class AssistantRequest(BaseModel):
    question: str = Field(min_length=2, max_length=500)
    language: Literal["tr", "en"] = "tr"
    use_my_profile: bool = Field(True, description="Tailor wording with the stored profile (signed-in users)")
    history: list[str] = Field(
        default=[], max_length=6, description="Previous questions of this chat (oldest first) for follow-ups"
    )


Action = Literal["complete_profile", "start_analysis", "build_routine"]


class AssistantResponse(BaseModel):
    mode: Literal["llm_grounded", "retrieval_only", "safety_refusal"]
    answer: str
    citations: list[CitationOut]
    provider: str
    model: str
    fallback_reason: str | None = None
    metrics: ExplanationMetrics
    disclaimer: str
    actions: list[Action] = Field(default=[], description="Screens the app should offer next")
