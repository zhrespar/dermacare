"""Fill the course's 10-slide final presentation template. Numbers = committed result files."""
import json, sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]; FIG = ROOT / "docs/report/figures"
s = json.loads((ROOT / "docs/evaluation/abc_summary.json").read_text())["summary"]
p = lambda v: f"%{v*100:.1f}".replace(".", ",")
A, B, C = s["A"], s["B"], s["C"]

T = {
 1: {"Text 3": "DermaCare: Çok Modlu Cilt Analizi ve Açıklanabilir YZ Tabanlı Kişiselleştirilmiş Cilt Bakım Öneri Sistemi",
     "Text 4": "Zahra Esparghami (230404904) · Mohammadparsa Malek (230404929) · Nardin Faridasl (230404956)\nAkademik Danışman: Prof. Dr. Güray Yılmaz · Sanayi: Serap Odabaşı (ANSE)"},
 2: {"Text 5": "Kozmetik ürün seçimi; görünür cilt bulgusu, profil ve kısıtlar birlikte düşünülmeden yapılıyor.",
     "Text 9": "Ürün seçimi reklam/yorum odaklı\nAynı bulgu, farklı alerji/bütçe/hassasiyet\nYalnız görüntü → güvensiz öneri\nYalnız beyan → görünür bulgu kaçar",
     "Text 13": "Fotoğraf + profil + doğrulanmış ürün verisi → açıklanabilir rutin\n3 görüntü modeli (akne, kırışıklık, göz altı)\n≥100 doğrulanmış ürün\nAtıflı RAG + LLM açıklama/asistan",
     "Text 17": "Kısıt ihlali %0 (alerji, bütçe, hassasiyet)\nModeller resmi testte raporlanır (%95 hedef)\nA/B/C: yalnız profil / yalnız görüntü / çok modlu\nSanayi: marka bağımsız, izlenebilir eşleştirme",
     "Text 19": "Projemiz kişiye uygun cilt bakımı seçimini çok modlu analiz + kural motoru + atıflı LLM ile çözmeyi ve kısıt ihlalini %0'da tutmayı hedefler."},
 3: {"Text 1": "Üç bağımsız araştırma veri seti + 100 doğrulanmış ürünlük katalog.",
     "Text 5": "Resmi test kümeleri model seçiminde kullanılmadı; akne testi sızıntı taramasından geçirildi.",
     "Text 9": "ACNE04: 4 şiddet sınıfı\nCelebA: Bags_Under_Eyes (ikili)\nFFHQ-Wrinkle: 1.000 piksel maskesi\nÜrün: 100 kayıt, tam INCI + üretici kaynağı\nGerçek kullanıcı fotoğrafı toplanmadı",
     "Text 13": "ACNE04 fold 0: 820 / 145 / 275 test\nCelebA: 161.750 / 9.857 + 9.658 kal. / 19.962\nFFHQ-W: 720 / 180 / 100\nArtırma yalnız eğitimde\nCelebA pozitif oran ≈ %20",
     "Text 17": "Akne: 1.457 görüntü hash taraması → 12 kesin çakışma, 17 görüntü çıkarıldı\nKatalog: 100 kabul / 0 ret (16 temizleyici, 34 serum, 30 nemlendirici, 8 göz, 7 SPF, 5 bakım)"},
 4: {"Text 1": "Fotoğraf → kalite → 3 model → triyaj → kural motoru → RAG + LLM açıklama.",
     "Text 5": "Otorite sırası: güvenlik/triyaj > kural motoru > doğrulanmış kaynak > LLM (yalnız ifade).",
     "Text 9": "Akne: V13 Global-Local ConvNeXt-T\nGöz altı: ConvNeXt-T + Platt (eşik 0,38)\nKırışıklık: 2 aşamalı U-Net + SegFormer\nKural motoru: sert filtre + 50/25/15/10\nRAG: çok dilli MiniLM, [S#] atıf (TR P@5 0,30→0,57)",
     "Text 13": "Akne: CE ConvNeXt-T alternatifi\nGöz altı: çoğunluk baseline'ı, DINOv2, topluluk\nKırışıklık: V2–V5 adayları (kabul kapısı)\nAynı bölünme, aynı metrik\nÖneri: A/B/C aynı katalog + kural sürümü",
     "Text 17": "PyTorch, timm, transformers, OpenCV\nFastAPI + PostgreSQL/pgvector\nFlutter mobil (Türkçe arayüz)\nEğitim: Tesla T4 · Çıkarım: CPU\nLLM: Gemini Flash-Lite (ücretsiz, ölçülerek seçildi)",
     "Text 19": "LLM ürün ekleyemez/çıkaramaz; atıfsız veya tıbbi ifade içeren çıktı kural metnine düşer."},
 5: {"Text 5": "Model seçimi doğrulamada, nihai sonuç resmi testte tek sefer; bootstrap %95 güven aralıkları.",
     "Text 9": "A/B/C: 30 sentetik senaryo, seed 2209\nAynı katalog (2026.12-v1) ve kural sürümü\nKırışıklık V2–V5 ablasyon adayları\nGöz altı: kimlik düzeyi bootstrap",
     "Text 13": "Akne: doğruluk, makro F1, QWK, MAE\nGöz altı: F1, recall, AUC, ECE, Brier\nKırışıklık: Dice, IoU, clDice, ms\nÖneri: kısıt ihlali, ihtiyaç karşılama, cilt tipi uyumu",
     "Text 17": "Geliştirme iş paketleri tamamlandı\nLezyon tespiti V2'ye ertelendi\nKırışıklık: V1 hattı korundu (B planı)\n63 backend + 5 mobil test, CI"},
 6: {"Text 5": "Baseline ile karşılaştırma ve güven aralıklarıyla; hiçbir modelde %95 hedefine ulaşılmadı.",
     "Text 11": f"Akne test: doğruluk %77,1 (GA %72,0–81,8), QWK 0,860, tüm hatalar ±1 derece\nGöz altı: makro F1 %78,3 vs baseline %44,4; AUC %90,8\nKırışıklık: Dice %64,3 (doğrulama %72,1)\nA/B/C: yalnız görüntü {p(B['constraint_violation_rate'])} ihlal → çok modlu {p(C['constraint_violation_rate'])}; ihtiyaç karşılama {p(A['mean_need_coverage'])} → {p(C['mean_need_coverage'])}"},
 7: {"Text 5": "Demo: iOS simülatöründe gerçek modeller, 100 ürünlük katalog ve Gemini ile uçtan uca test (16.12.2026).",
     "Text 9": "Bölgesel analiz + ortak 0–100 skor; sıkı fotoğraf kapısı\nÖncelikli 3 ürün, zaman çizelgesi, açılır gerekçeler\nAsistan: profil/rutin bağlamı, takip soruları, yönlendirme\nAsistan: 'yağlı cilt için temizleyici' → 5 katalog ürünü, üretici atıflı",
     "Text 13": "Akne 'Severe' sınıfı: recall %58,1 (az örnek)\nKırışıklık: ince çizgiler, val→test −7,8 puan\nSelfie ön işleme araştırma hizalamasıyla birebir değil → uyarı gösterilir",
     "Text 17": "iOS: rutin zaman çizelgesi · kişisel asistan"},
 8: {"Text 9": "Çalışan V1 prototip (mobil + API)\n3 dondurulmuş model (SHA-256)\n100 ürünlük doğrulanmış katalog\nAçık kaynak kod, testler, deney betikleri",
     "Text 13": "Çok modluluğun güvenliğe katkısı ölçüldü\nŞeffaf, atıflı açıklama\nTıbbi tanı yerine yönlendirme (triyaj)\nYeni soru: selfie alan kayması",
     "Text 17": "Marka bağımsız ürün–ihtiyaç–içerik eşleştirmesi\nAlerji/hassasiyet kısıtlarının otomatik uygulanması\nGerekçeli, denetlenebilir öneri kaydı\nPilot: danışman onaylı kural tablosu (V2)"},
 9: {"Text 9": "Geliştirme aşaması tamamlandı\nLezyon tespiti → V2\nKırışıklık V2–V5 reddedildi\nSonraki aşama: uzman + sanayi değerlendirmesi",
     "Text 13": "%95 hedefine ulaşılmadı\nA/B/C sentetik senaryolarla (otomatik)\nCilt tonu bazında analiz yok\nKırışıklık CPU'da birkaç saniye",
     "Text 17": "GitHub + CI; seed 2209; sürümlü katalog/kural\nVeri setleri araştırma lisanslı, paylaşılmadı\nGerçek kullanıcı fotoğrafı yok\nYZ kodlama asistanı kullanıldı, testlerle doğrulandı"},
 10: {"Text 9": "Fotoğraf + profil + doğrulanmış ürün verisini tek karar mekanizmasında birleştirdik; V1 uçtan uca çalışıyor.",
      "Text 13": f"Kısıt ihlali {p(B['constraint_violation_rate'])} → %0 (çok modlu)\nGöz altı AUC %90,8, akne QWK 0,860\nAtıflı, güvenlik denetimli LLM",
      "Text 17": "Test aşaması: ≥2 uzman kör değerlendirme + ANSE saha testi\nTÜBİTAK 2209-B ile V2: zengin RAG + ücretli LLM karşılaştırması\nLezyon tespiti + selfie hizalama doğrulaması"},
}

def put(shape, text):
    tf = shape.text_frame
    first = tf.paragraphs[0]
    runs = first.runs
    font = runs[0].font if runs else None
    size = font.size if font else None
    for para in tf.paragraphs[1:]:
        para._p.getparent().remove(para._p)
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    lines = text.split("\n")
    if runs: runs[0].text = lines[0]
    else: first.text = lines[0]
    for ln in lines[1:]:
        np_ = deepcopy_para(first); np_.runs[0].text = ln
    if size and len(text) > 160:
        for para in tf.paragraphs:
            for r in para.runs: r.font.size = Pt(max(9, size.pt - 1.5))

from copy import deepcopy
from pptx.text.text import _Paragraph
def deepcopy_para(par):
    new = deepcopy(par._p); par._p.getparent().append(new)
    return _Paragraph(new, par._parent)

def main(src, dst):
    prs = Presentation(src)
    for i, slide in enumerate(prs.slides, 1):
        for sh in list(slide.shapes):
            if sh.name in T.get(i, {}):
                put(sh, T[i][sh.name])
            if i == 7 and sh.name == "Text 17":
                sh.height = Inches(0.45)
                for k, img in enumerate(["sim3_timeline.png", "sim3_assistant.png"]):
                    slide.shapes.add_picture(str(FIG / img), sh.left + Inches(0.15 + k * 1.55), Inches(3.15),
                                             height=Inches(2.95))
            if i == 6 and sh.name == "Text 7":
                l, t, w, h = sh.left, sh.top, sh.width, sh.height
                sh._element.getparent().remove(sh._element)
                slide.shapes.add_picture(str(FIG / "cv_results.png"), Inches(1.0), Inches(2.05), height=Inches(2.25))
                slide.shapes.add_picture(str(FIG / "abc_comparison.png"), Inches(2.2), Inches(4.4), height=Inches(2.4))
    prs.save(dst); print("saved", dst)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
