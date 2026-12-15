"""Retrieval evaluation for the RAG knowledge base (verified product catalog).

Compares embedding back-ends on the SAME frozen catalog and the SAME query set. Relevance is
defined from the catalog's structured fields (category / targets / suitable_skin_types), never
from a model's output, so the ground truth is independent of the retriever being measured.

Queries are written by the team in Turkish (how users ask in the app) and English (how the
explanation service builds its queries from needs). This is a small engineering benchmark,
not a user study.

Run (DB with the imported catalog, ML venv for sentence-transformers):
    PYTHONPATH=backend:. backend/.venv-ml/bin/python eval/rag_eval.py --out docs/evaluation
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from statistics import mean

from app.db.session import SessionLocal
from app.models import Product
from app.services.catalog import current_version
from app.services.rag import InMemoryVectorStore, Retriever, build_embedder
from app.services.rag.catalog_kb import catalog_documents
from sqlalchemy import select

K = 5
BACKENDS = [
    ("hashing", "hashing-384 (lexical, previous default)"),
    ("sentence-transformers/all-MiniLM-L6-v2", "all-MiniLM-L6-v2 (English)"),
    ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "multilingual MiniLM-L12-v2"),
]

# (lang, query, categories, targets, skin types) — None = no constraint on that field.
QUERIES = [
    ("tr", "yağlı ve sivilceye eğilimli cilt için temizleyici", {"cleanser"}, {"acne_care"}, None),
    ("tr", "akne için leke ve sivilce bakım ürünü", {"treatment", "serum"}, {"acne_care"}, None),
    ("tr", "göz altı torbaları ve morlukları için krem", {"eye"}, {"under_eye_care"}, None),
    ("tr", "kırışıklık karşıtı gece serumu", {"serum"}, {"wrinkle_care"}, None),
    ("tr", "ince çizgiler için yaşlanma karşıtı nemlendirici", {"moisturizer"}, {"wrinkle_care"}, None),
    ("tr", "kuru cilt için yoğun nemlendirici", {"moisturizer"}, {"hydration"}, {"dry"}),
    ("tr", "güneşten koruyucu yüksek faktörlü krem", {"sunscreen"}, {"sun_protection"}, None),
    ("tr", "yağlı cilt için hafif nemlendirici", {"moisturizer"}, None, {"oily"}),
    ("tr", "cildi nemlendiren hyaluronik asitli serum", {"serum"}, {"hydration"}, None),
    ("tr", "nazik yüz temizleme jeli", {"cleanser"}, None, None),
    ("tr", "retinol içeren kırışıklık bakımı", None, {"wrinkle_care"}, None),
    ("tr", "niasinamid içeren sivilce serumu", {"serum"}, {"acne_care"}, None),
    ("en", "cleanser for oily acne-prone skin", {"cleanser"}, {"acne_care"}, None),
    ("en", "acne spot treatment", {"treatment", "serum"}, {"acne_care"}, None),
    ("en", "eye cream for dark circles and puffiness", {"eye"}, {"under_eye_care"}, None),
    ("en", "anti-wrinkle night serum", {"serum"}, {"wrinkle_care"}, None),
    ("en", "anti-aging moisturizer for fine lines", {"moisturizer"}, {"wrinkle_care"}, None),
    ("en", "rich moisturizer for dry skin", {"moisturizer"}, {"hydration"}, {"dry"}),
    ("en", "broad spectrum sunscreen SPF 50", {"sunscreen"}, {"sun_protection"}, None),
    ("en", "lightweight moisturizer for oily skin", {"moisturizer"}, None, {"oily"}),
    ("en", "hydrating hyaluronic acid serum", {"serum"}, {"hydration"}, None),
    ("en", "gentle face wash", {"cleanser"}, None, None),
    ("en", "retinol wrinkle care", None, {"wrinkle_care"}, None),
    ("en", "niacinamide serum for blemishes", {"serum"}, {"acne_care"}, None),
]


def relevant(p, cats, targets, skins) -> bool:
    return (
        (cats is None or p.category in cats)
        and (targets is None or bool(set(p.targets or []) & targets))
        and (skins is None or bool(set(p.suitable_skin_types or []) & skins))
    )


def run_backend(name: str, products: list, by_doc: dict) -> dict:
    backend = "hashing" if name == "hashing" else "sentence_transformers"
    emb = build_embedder(backend, name, 384)
    ret = Retriever(emb, InMemoryVectorStore(), top_k=50, min_score=-1.0)
    t0 = time.perf_counter()
    for doc, text in catalog_documents(products):
        ret.ingest(doc, text)
    index_s = time.perf_counter() - t0
    rows = []
    for lang, q, cats, targets, skins in QUERIES:
        n_rel = sum(relevant(p, cats, targets, skins) for p in products)
        t1 = time.perf_counter()
        hits = ret.retrieve(q)
        ms = (time.perf_counter() - t1) * 1000
        ranked: list[str] = []
        for h in hits:  # one entry per product (a product may have several chunks)
            if h.chunk.doc.doc_id not in ranked:
                ranked.append(h.chunk.doc.doc_id)
        top = [by_doc[d] for d in ranked[:K]]
        rel = [relevant(p, cats, targets, skins) for p in top]
        first = next((i + 1 for i, r in enumerate(rel) if r), None)
        rows.append(
            {
                "lang": lang,
                "query": q,
                "n_relevant_in_catalog": n_rel,
                "precision_at_5": sum(rel) / K,
                "hit_at_5": float(any(rel)),
                "mrr": 1 / first if first else 0.0,
                "latency_ms": round(ms, 1),
            }
        )

    def agg(rs):
        return {m: round(mean(r[m] for r in rs), 3) for m in ("precision_at_5", "hit_at_5", "mrr")}

    return {
        "backend": name,
        "index_seconds": round(index_s, 2),
        "all": agg(rows),
        "tr": agg([r for r in rows if r["lang"] == "tr"]),
        "en": agg([r for r in rows if r["lang"] == "en"]),
        "rows": rows,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/evaluation")
    a = ap.parse_args()
    with SessionLocal() as db:
        ver = current_version(db)
        products = list(db.scalars(select(Product).where(Product.catalog_version_id == ver.id)))
        for p in products:  # load relationships before the session closes
            _ = [i.ingredient.inci_name for i in p.ingredients]
    by_doc = {f"product:{p.id}": p for p in products}
    results = {
        "catalog_version": ver.id,
        "n_products": len(products),
        "n_queries": len(QUERIES),
        "k": K,
        "backends": [run_backend(n, products, by_doc) | {"label": lbl} for n, lbl in BACKENDS],
    }
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "rag_eval.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    for b in results["backends"]:
        print(b["label"], "| all", b["all"], "| tr", b["tr"], "| en", b["en"])


if __name__ == "__main__":
    main()
