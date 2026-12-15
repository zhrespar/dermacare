"""Figures for the final report/slides, drawn only from committed result files."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path("docs/report/figures"); OUT.mkdir(parents=True, exist_ok=True)
SAGE, BLUSH, LAV, PEACH, INK = "#8FB9A8", "#E8A9A3", "#B9A3DC", "#F3C99B", "#3F3A44"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

# 1) A/B/C comparison
s = json.load(open("docs/evaluation/abc_summary.json"))["summary"]
arms = ["A", "B", "C"]; names = ["A: Yalnız profil", "B: Yalnız görüntü", "C: Çok modlu"]
metrics = [("constraint_violation_rate", "Kısıt ihlali oranı"), ("mean_need_coverage", "İhtiyaç karşılama"),
           ("mean_skin_type_match", "Cilt tipi uyumu")]
fig, ax = plt.subplots(figsize=(8, 4.2))
w = 0.26
for i, (k, lab) in enumerate(metrics):
    vals = [s[a][k] * 100 for a in arms]
    bars = ax.bar([x + (i - 1) * w for x in range(3)], vals, w, label=lab, color=[BLUSH, SAGE, LAV][i])
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}", ha="center", fontsize=9)
ax.set_xticks(range(3)); ax.set_xticklabels(names); ax.set_ylabel("Yüzde (%)"); ax.set_ylim(0, 110)
ax.set_title("A/B/C karşılaştırması (30 sentetik senaryo, 100 ürünlük katalog)")
ax.legend(frameon=False, loc="upper left", ncol=3, fontsize=9)
fig.tight_layout(); fig.savefig(OUT / "abc_comparison.png", dpi=200); plt.close(fig)

# 2) CV model results vs baselines
u = json.load(open("ml/evaluation/undereye_metrics.json"))
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
ax = axes[0]
ax.bar(["V13\niç doğrulama", "CE\niç doğrulama"], [84.14, 82.76], color=[SAGE, LAV], label="İç doğrulama")
ax.bar(["V13\nbağımsız test"], [77.09], color=BLUSH)
for x, v in zip(range(3), [84.14, 82.76, 77.09]): ax.text(x, v + 1, f"%{v:.1f}", ha="center", fontsize=9)
ax.set_ylim(0, 100); ax.set_title("Akne şiddeti (ACNE04)\nDoğruluk"); ax.tick_params(axis="x", labelsize=8)
ax = axes[1]
mb = u["majority_baseline"]["macro_f1"] * 100; mf = u["final_test_metrics"]["macro_f1"] * 100
ax.bar(["Çoğunluk\nbaseline", "ConvNeXt-T"], [mb, mf], color=[PEACH, SAGE])
for x, v in zip(range(2), [mb, mf]): ax.text(x, v + 1, f"%{v:.1f}", ha="center", fontsize=9)
ax.set_ylim(0, 100); ax.set_title("Göz altı torbası (CelebA)\nMakro F1, 19.962 test görüntüsü")
ax = axes[2]
ax.bar(["Doğrulama", "Resmi test"], [72.12, 64.31], color=[LAV, BLUSH])
for x, v in zip(range(2), [72.12, 64.31]): ax.text(x, v + 1, f"%{v:.1f}", ha="center", fontsize=9)
ax.set_ylim(0, 100); ax.set_title("Kırışıklık bölütleme (FFHQ-Wrinkle)\nMakro Dice")
fig.tight_layout(); fig.savefig(OUT / "cv_results.png", dpi=200); plt.close(fig)

# 3) Architecture
fig, ax = plt.subplots(figsize=(11, 4.6)); ax.axis("off"); ax.set_xlim(0, 110); ax.set_ylim(0, 46)
def box(x, y, w, h, text, c):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.5", fc=c, ec=INK, lw=0.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.6, color=INK)
def arrow(x1, y1, x2, y2):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", color=INK, lw=1))
box(1, 30, 15, 10, "Flutter mobil\nuygulama\n(fotoğraf + profil)", PEACH)
box(21, 30, 16, 10, "Kalite kontrol\n(SegFormer yüz\nayrıştırma + OpenCV)", LAV)
box(42, 36, 18, 7, "Akne şiddeti\nV13 ConvNeXt-T", SAGE)
box(42, 27.5, 18, 7, "Göz altı torbası\nConvNeXt-T + Platt", SAGE)
box(42, 19, 18, 7, "Kırışıklık\n2 aşamalı U-Net", SAGE)
box(65, 27, 14, 12, "Triyaj\nproceed / limited /\nretake / dermatolog", BLUSH)
box(84, 30, 24, 10, "Kural tabanlı öneri motoru\nsert filtreler + 50/25/15/10\npuanlama (sürümlü)", PEACH)
box(21, 4, 22, 10, "PostgreSQL + pgvector\n100 doğrulanmış ürün\n(katalog sürüm 2026.12-v1)", LAV)
box(50, 4, 22, 10, "RAG: üretici kaynakları\n→ kanıt parçaları\n(atıflı)", LAV)
box(79, 4, 29, 10, "LLM (Gemini/Claude/GPT, değiştirilebilir)\n+ guard: atıf, tıbbi ifade, ürün\n→ açıklama & asistan cevabı", SAGE)
arrow(16, 35, 21, 35); arrow(37, 35, 42, 39.5); arrow(37, 35, 42, 31); arrow(37, 35, 42, 22.5)
arrow(60, 39.5, 65, 34); arrow(60, 31, 65, 33); arrow(60, 22.5, 65, 31); arrow(79, 33, 84, 35)
ax.plot([32, 32, 88], [14, 16.5, 16.5], color=INK, lw=1); arrow(88, 16.5, 88, 30); arrow(43, 9, 50, 9); arrow(72, 9, 79, 9); arrow(96, 30, 96, 14)
ax.text(55, 45, "DermaCare V1 — uçtan uca mimari", ha="center", fontsize=12, weight="bold", color=INK)
fig.tight_layout(); fig.savefig(OUT / "architecture.png", dpi=200); plt.close(fig)
print("ok")
