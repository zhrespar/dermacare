"""LLM model comparison for the grounded explanation step (same scenarios, same retriever).

Uses the A/B/C evaluation's seeded synthetic scenarios (multimodal mode, mode C), the verified
catalog as the knowledge base and the multilingual embedder. Each configured Gemini model writes the
Turkish routine explanation; the guard decides whether it is shown (llm_grounded) or replaced
by the rule template (fallback). Only models the project's free AI Studio key can reach are
called; nothing is filled in for models that were not run.

Run:
    set -a; . ./.env; set +a
    PYTHONPATH=backend:. backend/.venv-ml/bin/python eval/llm_eval.py --n 8 --out docs/evaluation
"""

from __future__ import annotations

import argparse
import json
import os
import random
import time
from pathlib import Path
from statistics import mean, median

from abc_eval import SEED, scenarios  # noqa: I001  (sibling module)
from app.db.session import SessionLocal
from app.schemas.recommendation import RecommendationRequest
from app.services.catalog import current_version, load_catalog
from app.services.llm.explain import explain
from app.services.llm.providers import GeminiProvider
from app.services.rag import InMemoryVectorStore, Retriever, build_embedder
from app.services.rag.catalog_kb import catalog_documents
from app.services.recommendation.engine import recommend

MODELS = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.1-flash-lite"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--out", type=Path, default=Path("docs/evaluation"))
    ap.add_argument("--pause", type=float, default=4.0, help="seconds between calls (free-tier rate limit)")
    a = ap.parse_args()
    key = os.environ["GEMINI_API_KEY"]

    from app.models import Product
    from sqlalchemy import select

    with SessionLocal() as db:
        ver = current_version(db)
        catalog = load_catalog(db, ver.id)
        orm = list(db.scalars(select(Product).where(Product.catalog_version_id == ver.id)))
        docs = catalog_documents(orm)
    retriever = Retriever(
        build_embedder("sentence_transformers", os.environ["RAG_EMBEDDING_MODEL"], 384), InMemoryVectorStore()
    )
    for doc, text in docs:
        retriever.ingest(doc, text)

    scen = scenarios(catalog, random.Random(SEED))[: a.n]
    recs = {
        sid: recommend(RecommendationRequest(mode="multimodal", profile=p, findings=f), catalog)
        for sid, p, f, _ in scen
    }
    rows = []
    for model in MODELS:
        prov = GeminiProvider(key, model, timeout_s=60)
        for sid, rec in recs.items():
            e = explain(rec, retriever, prov, "tr")
            m = e.metrics
            rows.append(
                {
                    "model": model,
                    "scenario": sid,
                    "mode": e.mode,
                    "fallback_reason": e.fallback_reason,
                    "latency_ms": m.latency_ms,
                    "input_tokens": m.input_tokens,
                    "output_tokens": m.output_tokens,
                    "grounded_ratio": m.grounded_ratio,
                    "safe": m.safe,
                    "n_citations": len(e.citations),
                }
            )
            print(model, sid, e.mode, e.fallback_reason, m.latency_ms, m.grounded_ratio, flush=True)
            time.sleep(a.pause)

    summary = {}
    for model in MODELS:
        rs = [r for r in rows if r["model"] == model]
        ok = [r for r in rs if r["mode"] == "llm_grounded"]
        lat = [r["latency_ms"] for r in rs if r["latency_ms"]]
        gr = [r["grounded_ratio"] for r in rs if r["grounded_ratio"] is not None]
        summary[model] = {
            "n": len(rs),
            "shown_rate": round(len(ok) / len(rs), 3),
            "fallback_reasons": sorted({r["fallback_reason"] for r in rs if r["fallback_reason"]}),
            "median_latency_ms": round(median(lat)) if lat else None,
            "mean_grounded_ratio": round(mean(gr), 3) if gr else None,
            "unsafe": sum(1 for r in rs if r["safe"] is False),
            "mean_output_tokens": round(mean(r["output_tokens"] for r in rs if r["output_tokens"]))
            if any(r["output_tokens"] for r in rs)
            else None,
        }
    a.out.mkdir(parents=True, exist_ok=True)
    result = {"catalog_version": ver.id, "summary": summary, "rows": rows}
    (a.out / "llm_eval.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
