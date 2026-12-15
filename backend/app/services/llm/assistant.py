"""Question answering over the verified knowledge base (RAG + LLM), with safety gates.

Flow: safety pre-check -> query expansion (TR->EN skincare terms) -> retrieval -> grounded LLM
answer -> guard (citations, medical wording) -> on any failure, a retrieval-only fallback that
lists the matching verified sources. The assistant never selects products for the routine;
that stays with the rule engine.
"""

from __future__ import annotations

import dataclasses
import re

from app.schemas.assistant import AssistantResponse
from app.schemas.explanation import CitationOut, ExplanationMetrics
from app.services.analysis import DISCLAIMER
from app.services.llm.base import LLMProvider, LLMRequest, LLMUnavailable
from app.services.llm.guard import CITATION_RE, FORBIDDEN_PATTERNS, check_output, normalize_citations
from app.services.rag import Retriever, ScoredChunk, to_citations

# Turkish -> English skincare terms so Turkish questions match the English source records.
GLOSSARY = {
    "akne": "acne blemish",
    "sivilce": "acne blemish breakouts",
    "kırışık": "wrinkles fine lines anti-aging",
    "kırışıklık": "wrinkles fine lines anti-aging",
    "ince çizgi": "fine lines",
    "göz altı": "under eye eye area puffiness dark circles",
    "göz çevresi": "eye area",
    "torba": "puffiness under eye",
    "nem": "hydration moisturizer",
    "nemlendir": "hydration moisturizer moisturizing",
    "kuru": "dry skin",
    "yağlı": "oily skin excess oil",
    "karma": "combination skin",
    "hassas": "sensitive skin",
    "güneş": "sunscreen spf sun protection",
    "spf": "sunscreen spf",
    "temizle": "cleanser cleansing",
    "serum": "serum",
    "krem": "cream moisturizer",
    "gece": "night evening pm",
    "akşam": "evening pm",
    "sabah": "morning am",
    "leke": "dark spots uneven tone",
    "gözenek": "pores",
    "bariyer": "skin barrier ceramide",
    "seramid": "ceramide",
    "retinol": "retinol",
    "niasinamid": "niacinamide",
    "hyaluronik": "hyaluronic acid",
    "salisilik": "salicylic acid",
    "c vitamini": "vitamin c ascorbic",
    "kullan": "directions how to use",
    "nasıl": "directions how to use",
    "uyarı": "warnings",
    "içerik": "ingredients",
}

SYSTEM_PROMPT = """You are DermaCare's cosmetic skincare assistant.
Rules:
- Answer ONLY from the SOURCES. Every sentence must cite at least one source as [S<n>].
  If the sources do not answer the question, say so briefly and suggest asking a pharmacist or dermatologist.
- Cosmetic information only: never diagnose, name diseases, mention prescription drugs,
  or promise treatment or cure. For medical concerns recommend a dermatologist.
- Do not invent products, ingredients, prices or claims that are not in the SOURCES.
- USER_CONTEXT (optional) describes the user's profile and analysis; use it only to tailor wording.
- Write in {language}. At most {max_sentences} sentences."""

_MEDICAL_RE = re.compile("|".join(FORBIDDEN_PATTERNS) + r"|\bilaç|\bkanser|\bkanama|\benfeksiyon", re.I)


def expand_query(q: str) -> str:
    low = q.lower()
    extra = [en for tr, en in GLOSSARY.items() if tr in low]
    return " ".join([q, *extra])


def _fallback_text(hits: list[ScoredChunk], cites, language: str, reason: str) -> str:
    tr = language == "tr"
    if reason == "medical_question":
        return (
            "Bu soru tıbbi bir değerlendirme gerektiriyor. DermaCare kozmetik bir karar destek "
            "aracıdır; lütfen bir dermatoloğa danışın."
            if tr
            else "This question needs a medical assessment. Please consult a dermatologist."
        )
    if not hits:
        return (
            "Doğrulanmış kaynaklarda bu soruya uygun bilgi bulunamadı."
            if tr
            else "No verified source matched this question."
        )
    head = "İlgili doğrulanmış kaynaklar:" if tr else "Relevant verified sources:"
    lines = [head]
    for c, h in zip(cites, hits, strict=True):
        snippet = h.chunk.text[:220].rstrip() + ("…" if len(h.chunk.text) > 220 else "")
        lines.append(f"[{c.source_id}] {c.title}: {snippet}")
    return "\n".join(lines)


def ask(
    question: str,
    retriever: Retriever,
    provider: LLMProvider,
    language: str = "tr",
    user_context: str | None = None,
    max_output_tokens: int = 600,
    temperature: float = 0.2,
    min_grounded: float = 0.6,
) -> AssistantResponse:
    question = question.strip()

    def out(mode, text, cites, reason, metrics, prov="none", model="none"):
        return AssistantResponse(
            mode=mode,
            answer=text,
            citations=[CitationOut(**c.__dict__) for c in cites],
            provider=prov,
            model=model,
            fallback_reason=reason,
            metrics=metrics,
            disclaimer=DISCLAIMER,
        )

    if _MEDICAL_RE.search(question):
        return out(
            "safety_refusal",
            _fallback_text([], [], language, "medical_question"),
            [],
            "medical_question",
            ExplanationMetrics(),
        )

    hits = retriever.retrieve(expand_query(question))
    cites = to_citations(hits)
    base = ExplanationMetrics(retrieved_chunks=len(hits))

    def fallback(reason, metrics=base, prov="none", model="none"):
        return out(
            "retrieval_only",
            _fallback_text(hits, cites, language, reason),
            cites,
            reason,
            metrics,
            prov,
            model,
        )

    if not hits:
        return fallback("no_verified_sources")
    if provider.name == "disabled":
        return fallback("llm_disabled")

    sources = "\n".join(
        f"[{c.source_id}] {c.title} ({c.publisher}): {h.chunk.text}" for c, h in zip(cites, hits, strict=True)
    )
    user = f"QUESTION: {question}\n"
    if user_context:
        user += f"USER_CONTEXT: {user_context[:1500]}\n"
    user += f"SOURCES:\n{sources}"
    system = SYSTEM_PROMPT.format(language="Turkish" if language == "tr" else "English", max_sentences=6)
    try:
        req = LLMRequest(system, user, max_output_tokens, temperature, purpose="assistant")
        resp = provider.generate(req)
    except LLMUnavailable:
        return fallback("llm_unavailable")
    resp = dataclasses.replace(resp, text=normalize_citations(resp.text))

    report = check_output(resp.text, {c.source_id for c in cites}, set(), set())
    metrics = ExplanationMetrics(
        latency_ms=resp.latency_ms,
        input_tokens=resp.input_tokens,
        output_tokens=resp.output_tokens,
        est_cost_usd=resp.est_cost_usd,
        grounded_ratio=report.grounded_ratio,
        safe=report.safe,
        retrieved_chunks=len(hits),
    )
    if not report.passes(min_grounded):
        return fallback("guard_rejected", metrics, resp.provider, resp.model)
    used = set(CITATION_RE.findall(resp.text))
    return out(
        "llm_grounded",
        resp.text.strip(),
        [c for c in cites if c.source_id in used],
        None,
        metrics,
        resp.provider,
        resp.model,
    )
