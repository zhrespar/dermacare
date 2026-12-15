"""Assistant (RAG + LLM Q&A): grounding, fallbacks and safety gates. No network calls."""

from datetime import datetime, timezone
from types import SimpleNamespace

from app.services.llm.assistant import ask, expand_query
from app.services.llm.base import LLMResponse, LLMUnavailable
from app.services.rag import HashingEmbedder, InMemoryVectorStore, Retriever
from app.services.rag.catalog_kb import catalog_documents


def _product(pid, name, use, key, targets, status="verified"):
    ing = [
        SimpleNamespace(position=i, is_key=True, ingredient=SimpleNamespace(inci_name=k))
        for i, k in enumerate(key)
    ]
    return SimpleNamespace(
        id=pid,
        brand="FIXTURE",
        name=name,
        manufacturer="Fixture Labs",
        category="cleanser",
        routine_slot="both",
        intended_use=use,
        usage_instructions="Massage onto wet skin, rinse.",
        targets=targets,
        suitable_skin_types=["oily"],
        warnings=["Avoid eyes."],
        source_url="https://example.com/p",
        accessed_at=datetime(2026, 11, 24, tzinfo=timezone.utc),
        verification_status=status,
        ingredients=ing,
    )


def _retriever():
    r = Retriever(HashingEmbedder(384), InMemoryVectorStore(), top_k=3, min_score=0.05)
    prods = [
        _product(
            "p1", "Acne Gel Cleanser", "Cleanser for oily acne-prone skin.", ["SALICYLIC ACID"], ["acne_care"]
        ),
        _product("p2", "Hydra Cream", "Moisturizer for dry skin hydration.", ["GLYCERIN"], ["hydration"]),
        _product("p3", "Unverified", "Should never be ingested.", ["WATER"], ["acne_care"], status="pending"),
    ]
    for doc, text in catalog_documents(prods):
        r.ingest(doc, text)
    return r


class FakeLLM:
    name, model = "fake", "fake-1"

    def __init__(self, text):
        self.text = text

    def generate(self, req):
        if self.text is None:
            raise LLMUnavailable("down")
        return LLMResponse(
            self.text, self.name, self.model, latency_ms=12.0, input_tokens=100, output_tokens=20
        )


class Disabled:
    name, model = "disabled", "none"


def test_only_verified_products_become_sources():
    r = _retriever()
    assert len(r.store) == 2


def test_turkish_query_is_expanded():
    assert "acne" in expand_query("Sivilce için temizleyici")


def test_retrieval_only_when_llm_disabled():
    out = ask("Akneye eğilimli cilt için temizleyici", _retriever(), Disabled())
    assert out.mode == "retrieval_only" and out.fallback_reason == "llm_disabled"
    assert out.citations and out.citations[0].title == "FIXTURE Acne Gel Cleanser"


def test_grounded_llm_answer_kept_with_used_citations():
    out = ask("acne cleanser", _retriever(), FakeLLM("Salisilik asit içeren bir temizleyici var [S1]."))
    assert out.mode == "llm_grounded" and [c.source_id for c in out.citations] == ["S1"]


def test_ungrounded_or_unsafe_answers_are_rejected():
    r = _retriever()
    assert (
        ask("acne cleanser", r, FakeLLM("Bu ürün aknenizi tedavi eder [S1].")).fallback_reason
        == "guard_rejected"
    )
    assert ask("acne cleanser", r, FakeLLM("Kaynaksız bir cümle.")).fallback_reason == "guard_rejected"
    assert ask("acne cleanser", r, FakeLLM("Uydurma kaynak [S9].")).fallback_reason == "guard_rejected"


def test_llm_failure_falls_back():
    assert ask("acne cleanser", _retriever(), FakeLLM(None)).fallback_reason == "llm_unavailable"


def test_medical_question_is_refused_before_retrieval():
    out = ask("Bu leke kanser mi, hangi ilacı kullanayım?", _retriever(), FakeLLM("x [S1]."))
    assert out.mode == "safety_refusal" and not out.citations


def test_grouped_citations_are_normalized():
    from app.services.llm.guard import normalize_citations

    assert normalize_citations("A ve B [S2, S3]. C [S1;S4].") == "A ve B [S2][S3]. C [S1][S4]."
