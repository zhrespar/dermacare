"""Turn the verified product catalog into RAG source documents.

Each product record was verified by the catalog team against the manufacturer page in
`source_url`, so the record itself is a citable source. Only `verified` products are used.
The text is built from stored fields only; nothing is added or paraphrased here.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date

from app.services.rag.documents import SourceDocument


def _join(v) -> str:
    if not v:
        return ""
    return ", ".join(str(x) for x in v) if isinstance(v, list | tuple | set) else str(v)


def product_document(p) -> tuple[SourceDocument, str] | None:
    """`p` is an ORM Product (or any object with the same attributes)."""
    if getattr(p, "verification_status", None) != "verified" or not getattr(p, "source_url", None):
        return None
    key = [i.ingredient.inci_name for i in sorted(p.ingredients, key=lambda x: x.position) if i.is_key]
    accessed = p.accessed_at.date() if hasattr(p.accessed_at, "date") else p.accessed_at
    topics = tuple(
        sorted({*(p.targets or []), p.category, *(s.lower() for s in key), *(p.suitable_skin_types or [])})
    )
    doc = SourceDocument(
        doc_id=f"product:{p.id}",
        title=f"{p.brand} {p.name}",
        source_type="manufacturer",
        source_url=p.source_url,
        publisher=p.manufacturer or p.brand,
        accessed_at=accessed or date.today(),
        license="Manufacturer product information; cited, not redistributed",
        verification_status="verified",
        language="en",
        topics=topics,
    )
    parts = [
        f"Product: {p.brand} {p.name}. Category: {p.category}. Routine time: {p.routine_slot}.",
        f"Intended use: {p.intended_use}" if p.intended_use else "",
        f"Key ingredients: {_join(key)}." if key else "",
        f"Suitable skin types: {_join(p.suitable_skin_types)}." if p.suitable_skin_types else "",
        f"Addresses: {_join(p.targets)}." if p.targets else "",
        f"Directions: {p.usage_instructions}" if p.usage_instructions else "",
        f"Warnings: {_join(p.warnings)}" if p.warnings else "",
    ]
    return doc, "\n\n".join(x for x in parts if x)


def catalog_documents(products: Iterable) -> list[tuple[SourceDocument, str]]:
    return [d for d in (product_document(p) for p in products) if d]
