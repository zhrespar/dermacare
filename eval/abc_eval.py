"""A/B/C controlled comparison of the recommendation engine (TÜBİTAK 2209-B research question).

A = profile_only, B = image_only, C = multimodal. All three use the SAME frozen catalog version,
the SAME rules version and the SAME 30 scenarios. Scenarios are SYNTHETIC (seeded): a synthetic
user profile + synthetic image findings. They do not represent real people, and the findings are
not paired with real photos (the three datasets are independent, see the proposal).

Automatic metrics only. The proposal's blind expert rating (>=2 experts, 90 outputs) is a
separate human step; this script exports the blinded sheet for it (expert_sheet.csv).

Run (DB with the imported catalog):
    PYTHONPATH=backend:. backend/.venv/bin/python eval/abc_eval.py --out docs/evaluation
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path
from statistics import mean

from app.db.session import SessionLocal
from app.schemas.recommendation import FindingsIn, ProfileIn, RecommendationRequest
from app.services.catalog import current_version, load_catalog
from app.services.recommendation.engine import recommend
from app.services.recommendation.rules import RULES_VERSION, SENSITIVE_WARNING_TAGS

SEED = 2209
N = 30
MODES = {"A": "profile_only", "B": "image_only", "C": "multimodal"}
NEEDS = ["acne_care", "wrinkle_care", "under_eye_care", "hydration"]


def scenarios(catalog, rng: random.Random):
    common = sorted({i for p in catalog for i in p.inci})
    out = []
    for k in range(N):
        sev = rng.choice([None, "mild", "moderate", "severe"])
        wr = rng.choice([0.0, 0.0, round(rng.uniform(0.01, 0.12), 3)])
        ue = rng.random() < 0.35
        prof = ProfileIn(
            skin_type=rng.choice(["dry", "oily", "combination", "normal"]),
            sensitivity=rng.choice(["none", "mild", "high"]),
            allergies=rng.sample(common, rng.choice([0, 1, 2])),
            goals=rng.sample(NEEDS, rng.choice([0, 1, 2])),
            budget_max=rng.choice([None, 500.0, 900.0, 1500.0]),
        )
        find = FindingsIn(
            acne_severity=sev, wrinkle_area_ratio=wr, under_eye_present=ue, triage_action="proceed"
        )
        truth = set(prof.goals) | {"sun_protection"}
        if sev:
            truth.add("acne_care")
        if wr > 0:
            truth.add("wrinkle_care")
        if ue:
            truth.add("under_eye_care")
        out.append((f"S{k + 1:02d}", prof, find, truth))
    return out


def evaluate(catalog, scen):
    by_id = {p.id: p for p in catalog}
    rows = []
    for sid, prof, find, truth in scen:
        blocked = {a.lower() for a in (prof.allergies or [])}
        for label, mode in MODES.items():
            rec = recommend(RecommendationRequest(mode=mode, profile=prof, findings=find), catalog)
            ids = [s.product_id for s in rec.morning_routine + rec.evening_routine]
            prods = [by_id[i] for i in dict.fromkeys(ids)]
            viol = 0
            for p in prods:
                if blocked & {i.lower() for i in p.inci}:
                    viol += 1
                elif prof.budget_max is not None and p.price is not None and p.price > prof.budget_max:
                    viol += 1
                elif prof.sensitivity == "high" and SENSITIVE_WARNING_TAGS & set(p.warnings):
                    viol += 1
            covered = {n for n in truth if any(n in p.targets for p in prods)}
            skin_ok = [prof.skin_type in p.suitable_skin_types for p in prods if p.suitable_skin_types]
            rows.append(
                {
                    "scenario": sid,
                    "arm": label,
                    "mode": mode,
                    "n_products": len(prods),
                    "violating_products": viol,
                    "need_coverage": round(len(covered) / len(truth), 3),
                    "skin_type_match": round(mean(skin_ok), 3) if skin_ok else None,
                    "true_needs": ";".join(sorted(truth)),
                    "derived_needs": ";".join(rec.needs),
                    "routine": ";".join(f"{p.brand} {p.name}" for p in prods),
                }
            )
    return rows


def summarise(rows):
    out = {}
    for label, mode in MODES.items():
        r = [x for x in rows if x["arm"] == label]
        tot = sum(x["n_products"] for x in r)
        sk = [x["skin_type_match"] for x in r if x["skin_type_match"] is not None]
        out[label] = {
            "mode": mode,
            "scenarios": len(r),
            "mean_products_per_routine": round(mean(x["n_products"] for x in r), 2),
            "constraint_violation_rate": round(sum(x["violating_products"] for x in r) / tot, 4)
            if tot
            else 0.0,
            "scenarios_with_violation": sum(1 for x in r if x["violating_products"]),
            "mean_need_coverage": round(mean(x["need_coverage"] for x in r), 3),
            "mean_skin_type_match": round(mean(sk), 3) if sk else None,
            "empty_routines": sum(1 for x in r if x["n_products"] == 0),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("docs/evaluation"))
    a = ap.parse_args()
    with SessionLocal() as db:
        ver = current_version(db)
        catalog = load_catalog(db, ver.id)
    rng = random.Random(SEED)
    rows = evaluate(catalog, scenarios(catalog, rng))
    summ = summarise(rows)
    a.out.mkdir(parents=True, exist_ok=True)
    with open(a.out / "abc_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    shuffled = random.Random(SEED + 1).sample(rows, len(rows))  # blind order for experts
    with open(a.out / "expert_sheet.csv", "w", newline="") as f:
        cols = ["item", "true_needs", "routine", "expert_1_score_1to5", "expert_2_score_1to5"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for i, r in enumerate(shuffled):
            w.writerow({"item": f"R{i + 1:03d}", "true_needs": r["true_needs"], "routine": r["routine"]})
    with open(a.out / "expert_sheet_KEY_do_not_share.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "scenario", "arm"])
        for i, r in enumerate(shuffled):
            w.writerow([f"R{i + 1:03d}", r["scenario"], r["arm"]])
    meta = {
        "seed": SEED,
        "scenarios": N,
        "catalog_version": ver.label if hasattr(ver, "label") else str(ver.id),
        "catalog_products": len(catalog),
        "rules_version": RULES_VERSION,
        "synthetic": True,
        "summary": summ,
    }
    (a.out / "abc_summary.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
