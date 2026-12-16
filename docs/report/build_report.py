"""Fill the course's final-report template (.docx) with DermaCare V1 content.

Every number comes from committed result files (ml/evaluation/*, docs/evaluation/*).
Team names / student numbers are left as placeholders on purpose.

    python3 docs/report/build_report.py <template.docx> <output.docx>
"""

import json
import sys
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "docs/report/figures"
abc = json.loads((ROOT / "docs/evaluation/abc_summary.json").read_text())["summary"]
ue = json.loads((ROOT / "ml/evaluation/undereye_metrics.json").read_text())
A, B, C = abc["A"], abc["B"], abc["C"]
pct = lambda v: f"%{v * 100:.1f}".replace(".", ",")  # noqa: E731

SECTIONS = {
    "[Özeti buraya yazınız.]": [
        "Cilt bakım ürünlerinin ve içeriklerinin çeşitlenmesi, kullanıcıların görünür cilt özelliklerine, "
        "hassasiyetlerine ve kısıtlarına (alerji, bütçe) uygun ürünü seçmesini zorlaştırmaktadır. Bu projede tek bir "
        "yüz fotoğrafından akne şiddeti, kırışıklık/ince çizgi ve göz altı torbalanmasını analiz eden; bulguları "
        "kullanıcı profili ve doğrulanmış bir ürün/içerik veri tabanıyla birleştirerek açıklanabilir sabah/akşam "
        "bakım rutini öneren DermaCare mobil karar destek prototipinin (V1) geliştirilmesi amaçlanmıştır.",
        "Görüntü analizinde üç ayrı model transfer öğrenme ile geliştirilmiştir: ACNE04 üzerinde dört seviyeli akne "
        "şiddeti sınıflandırması (V13 Global-Local ConvNeXt-Tiny), CelebA üzerinde göz altı torbası ikili "
        "sınıflandırması (ConvNeXt-Tiny + Platt kalibrasyonu) ve FFHQ-Wrinkle üzerinde iki aşamalı U-Net ile "
        "kırışıklık bölütlemesi. Akne modeli, sızıntı taraması yapılmış 275 bağımsız test görüntüsünde %77,1 "
        "doğruluk, %75,5 makro F1 ve 0,860 karesel ağırlıklı kappa; göz altı modeli 19.962 resmi test "
        "görüntüsünde %85,6 doğruluk, %78,3 makro F1 ve %90,8 ROC-AUC; kırışıklık modeli 100 resmi test "
        "görüntüsünde %64,3 makro Dice elde etmiştir.",
        "Öneri katmanı, LLM'den bağımsız, sürümlenmiş ve tekrar üretilebilir bir kural motorudur: önce zorunlu "
        "kısıtlar (alerji, geçmiş reaksiyon, bütçe, hassasiyet uyarısı) uygulanır, kalan ürünler 50/25/15/10 "
        "ağırlıklı puanla sıralanır. 100 doğrulanmış üründen oluşan katalog PostgreSQL'e aktarılmıştır. RAG "
        "(erişimle zenginleştirilmiş üretim) katmanı ürün kayıtlarının üretici kaynaklarını kanıt olarak kullanır; "
        "LLM yalnızca bu kaynaklara atıf yaparak açıklama ve soru-cevap üretir, çıktılar atıf ve tıbbi ifade "
        "denetiminden geçemezse kural tabanlı metne dönülür.",
        f"Araştırma sorusu 30 kontrollü sentetik senaryoda sınanmıştır: yalnız görüntüye dayalı yaklaşımda önerilen "
        f"ürünlerin {pct(B['constraint_violation_rate'])}'i kullanıcı kısıtlarını ihlal ederken, çok modlu "
        f"yaklaşımda ihlal oranı {pct(C['constraint_violation_rate'])} olmuş ve ihtiyaç karşılama oranı yalnız "
        f"profile göre {pct(A['mean_need_coverage'])}'den {pct(C['mean_need_coverage'])}'e yükselmiştir. Proje kapsamındaki geliştirme "
        "hedefleri tamamlanmış; kör uzman değerlendirmesi ve sanayi kuruluşuyla saha değerlendirmesi, değerlendirme "
        "protokolü ve formları hazır olarak bir sonraki aşama olan test ve doğrulama sürecine planlanmıştır. Sistem tıbbi "
        "tanı veya tedavi amacı taşımaz; düşük kalite veya kapsam dışı durumlarda akışı sınırlandırır ya da "
        "dermatoloğa yönlendirir.",
    ],
    "[4-6 anahtar kelime]": [
        "Bilgisayarlı görü, cilt analizi, çok modlu öneri sistemi, açıklanabilir yapay zekâ, RAG, büyük dil modelleri"
    ],
    "[Hangi problemi çözüyorsunuz? Problem neden önemlidir? Gerçek kullanım bağlamı nedir?]": [
        "Kozmetik ürün seçimi çoğunlukla reklam, yorum veya tek bir bilgi kaynağına dayanmaktadır. Görsel olarak "
        "benzer cilt bulgularına sahip iki kullanıcının cilt tipi, hassasiyet öyküsü, alerjileri ve bütçesi "
        "farklı olabileceğinden yalnızca görüntü analizine ya da yalnızca kullanıcı beyanına dayanan yaklaşımlar "
        "hem kişiselleştirme hem de güvenlik açısından yetersiz kalmaktadır. Örneğin bir kullanıcının alerjik "
        "olduğu içerik, görüntüden çıkarılan ihtiyaca uyan bir üründe bulunabilir.",
        "Gerçek kullanım bağlamı, kullanıcının telefonla tek bir ön yüz fotoğrafı çekip kısa bir profil formu "
        "doldurduğu ve sonucunda gerekçeleriyle birlikte sabah/akşam bakım rutini aldığı bir mobil uygulamadır. "
        "Sanayi tarafında ise farklı üreticilere ait ürünlerin içerik, kategori ve üretici uyarıları üzerinden ortak "
        "ve izlenebilir kurallarla değerlendirilmesi ihtiyacı bulunmaktadır.",
    ],
    "[Ana amaç ve ölçülebilir alt hedefleri maddeler halinde yazınız.]": [
        "Ana amaç: Görüntü analizi, kullanıcı profili ve doğrulanmış ürün/içerik verisini tek bir karar "
        "mekanizmasında birleştiren, açıklanabilir ve güvenlik katmanlı bir mobil karar destek prototipi geliştirmek.",
        "H1 – Üç görünür cilt özelliği için resmi/bağımsız test kümesinde raporlanmış modeller (akne şiddeti, "
        "kırışıklık bölütleme, göz altı torbası).",
        "H2 – En az 100 doğrulanmış ürün kaydından oluşan, sürümlenmiş ürün/içerik veri tabanı.",
        "H3 – Zorunlu kısıt ihlali %0 olan, tekrar üretilebilir kural tabanlı öneri motoru.",
        "H4 – Kaynak atıflı RAG + LLM açıklama ve soru-cevap modülü; atıfsız veya tıbbi iddia içeren çıktının "
        "kullanıcıya ulaşmaması.",
        "H5 – Uçtan uca çalışan mobil prototip (kayıt, profil, fotoğraf, kalite kontrolü, analiz, rutin, ürün "
        "detayı, geçmiş, asistan).",
        "H6 – Yalnız profil / yalnız görüntü / çok modlu yaklaşımların 30 kontrollü senaryoda karşılaştırılması.",
    ],
    "[Çalışmanın kapsamı, mevcut yaklaşımlardan farkı ve beklenen katkısı.]": [
        "Kapsam üç görünür özellikle (akne şiddeti, kırışıklık/ince çizgi, göz altı torbası) ve kozmetik bakım "
        "önerisiyle sınırlıdır; sistem hastalık sınıflandırması yapmaz. Projenin farkı, öneriyi doğrudan "
        "model çıktısından veya bir LLM'den üretmek yerine katmanlı bir otorite sırası kurmasıdır: (1) güvenlik/"
        "triyaj katmanı, (2) zorunlu kısıtları uygulayan ve sürümlenen kural motoru, (3) doğrulanmış kaynaklar, "
        "(4) yalnızca ifade üreten LLM. LLM ürün ekleyemez, çıkaramaz, sıralamayı değiştiremez; her cümlesi bir "
        "kaynağa atıf yapmak zorundadır.",
        "Beklenen katkı, çok modlu yaklaşımın tek kaynaklı yaklaşımlara göre kısıt ihlali ve ihtiyaç karşılama "
        "açısından farkının kontrollü olarak ölçülmesi ve marka bağımsız, izlenebilir bir ürün değerlendirme "
        "altyapısının sanayi kullanımına uygun biçimde ortaya konmasıdır.",
    ],
    "[Probleme ve kullanılan yönteme doğrudan ilişkili temel çalışmalar. Uzun literatür taraması yerine "
    "karşılaştırmalı ve seçici bir özet.]": [
        "Akne değerlendirmesinde ACNE04 veri seti ve etiket dağılımı öğrenmesiyle şiddet sınıflandırması ile lezyon "
        "sayımını birlikte ele alan çalışma [1] temel referanstır. Kırışıklık bölütlemesinde FFHQ-Wrinkle veri seti "
        "ve doku haritası tabanlı zayıf denetimle ön eğitim yaklaşımı [2] kullanılmıştır. Göz altı torbası için "
        "CelebA yüz öznitelikleri [3] ikili etiket olarak kullanılmıştır; bu etiket tıbbi şiddet ölçüsü değildir.",
        "Mimari tarafında ConvNeXt [4] güncel ve verimli bir evrişimli omurga, U-Net [5] tıbbi/ince yapı "
        "bölütlemesinde standart, SegFormer [6] ise yüz ayrıştırmada [7] kullanılan transformer tabanlı bir "
        "bölütleyicidir. Olasılık kalibrasyonu için Platt ölçeklemesi [8] uygulanmıştır. Bilgiye dayalı metin "
        "üretiminde RAG [9], LLM çıktılarının doğrulanabilir kaynaklara bağlanmasını sağlar. Dermatoloji yapay "
        "zekâsında farklı cilt tonlarında performans farkları bildirildiğinden [10] sonuçlar veri seti kapsamıyla "
        "sınırlı yorumlanmıştır.",
    ],
    "[Veri seti ve hazırlama sürecini açıklayınız. Gerekli tablo/şekilleri ekleyiniz.]": [
        "Görüntü verileri (Tablo A): ACNE04 [1] – akne şiddeti, 4 sınıf (Mild/Moderate/Severe/Very Severe); "
        "resmi fold 0 kullanılmış, 820 eğitim ve 145 iç doğrulama görüntüsü. Resmi 292 test görüntüsünün tamamı "
        "(1.457 görüntü) kesin hash ve algısal hash ile taranmış; eğitimle çakışan 12 kesin ve 19 aday yakın "
        "kopya nedeniyle 17 görüntü çıkarılarak 275 görüntülük birincil bağımsız test kümesi oluşturulmuştur.",
        "CelebA [3] – Bags_Under_Eyes ikili özniteliği; 'Clean V2' protokolüyle 161.750 eğitim, 9.857 model "
        "seçimi, 9.658 kalibrasyon ve 1.000 kimliğe ait 19.962 resmi test görüntüsü. Pozitif sınıf oranı yaklaşık "
        "%20'dir (çoğunluk sınıfı baseline doğruluğu %79,7). Eşik (0,38) ve kalibrasyon test öncesinde "
        "sabitlenmiştir.",
        "FFHQ-Wrinkle [2] – 1.000 manuel kırışıklık maskesi; 720 geliştirme-eğitim, 180 geliştirme-doğrulama ve "
        "100 resmi test görüntüsü. Yeni ince ayar deneylerinde resmi test kümesi hiç kullanılmamıştır.",
        "Ürün verisi: 100 ürün kaydı (16 temizleyici, 34 serum, 30 nemlendirici, 8 göz kremi, 7 güneş koruyucu, "
        "5 bakım ürünü). Her kayıt üretici sayfasındaki tam INCI listesi, kullanım talimatı, uyarılar ve kaynak "
        "bağlantısıyla doğrulanmış (verification_status = verified), fiyatlar erişim tarihli olarak TRY cinsinden "
        "not edilmiştir. Open Beauty Facts yalnızca keşif kaynağı olarak kullanılmış, doğrulama kaynağı kabul "
        "edilmemiştir. İçe aktarma aracı doğrulanmamış veya kaynağı eksik satırları reddeder (100/100 kabul).",
        "Sızıntı önlemleri: veri artırma yalnızca eğitim kümesinde; resmi test kümeleri model seçimi ve eşik "
        "ayarında kullanılmamıştır. Kişisel veri: proje kapsamında gerçek kullanıcı fotoğrafı toplanmamıştır; "
        "uygulama fotoğrafı yalnızca bellekte tutar ve saklamaz.",
    ],
    "[Mümkünse bir mimari diyagramı veya işlem akışı ekleyiniz.]": [
        "Sistem mimarisi Şekil 1'de verilmiştir. Mobil istemci Flutter ile, sunucu FastAPI (Python) ile, veri "
        "katmanı PostgreSQL + pgvector ile geliştirilmiştir. Görüntü önce biçim kontrolünden, ardından SegFormer "
        "yüz ayrıştırma ve OpenCV ölçümleriyle (bulanıklık, parlaklık, yüz alanı) kalite kontrolünden geçer. "
        "Kullanılabilirlik kapısı, ayrıştırma haritasından gözlerin ve göz altının görünürlüğünü, gözlüğü, alnı "
        "örten saçı, başın yatay dönüşünü ve yana eğikliğini, yüz derisinin parlaklığını ve sol/sağ ışık farkını "
        "ölçer; herhangi biri eşiği aşarsa modeller hiç çalıştırılmaz ve kullanıcıdan gerekçesiyle yeniden çekim "
        "istenir. Eşikler geçicidir ve yalnızca birkaç örnek görüntüyle ayarlanmıştır.",
        "Bölgesel analiz ve ortak skor: yüz ayrıştırma haritasından alın, burun, sol/sağ yanak, çene ve iki göz "
        "altı bölgesi çıkarılır. Her bölge için kırışıklık maskesinin kapladığı deri oranı ve akne modelinin "
        "uzamsal dikkatinin yüz içindeki payı raporlanır (lezyon dedektörü bulunmadığından akne için bölgesel "
        "lezyon sayısı verilmez). Üç bulgu tek bir 0–100 ölçeğiyle gösterilir: akne = 12,5 + 25·E (E: ACNE04 "
        "beklenen derece), kırışıklık = min(100, alan oranı / 0,08 · 100), göz altı = kalibre olasılık · 100; "
        "seviye bantları tüm modellerde aynıdır (0–24 düşük, 25–49 orta, 50–74 yüksek, 75–100 çok yüksek). Bu "
        "skor bir doğruluk veya model güveni ölçüsü değil, bulgunun büyüklüğünü ifade eder ve eşikleri geçicidir. "
        "Öneri motoru, her rutinde bu skorlar ve kullanıcı hedefleriyle ağırlıklandırılmış en önemli 3 adımı "
        "işaretler; her ürün için hedeflenen ihtiyaç, ilgili etken madde ve cilt tipi uyumundan oluşan kısa bir "
        "gerekçe gösterilir. LLM açıklaması ve RAG yalnızca bu skor ve sıralamayı aktarır, değiştiremez.",
        "Modeller: (i) Akne – V13 Global-Local ConvNeXt-Tiny (28,5 M parametre), 224×224 giriş, ImageNet "
        "normalizasyonu; alternatif olarak çapraz entropili ConvNeXt-Tiny (CE) karşılaştırılmıştır. (ii) Göz altı "
        "– ConvNeXt-Tiny (27,8 M parametre), ikili çıktı + Platt kalibrasyonu p = σ(0,842·z − 0,586), karar eşiği "
        "0,38. (iii) Kırışıklık – resmi FFHQ-Wrinkle uygulamasının iki aşamalı U-Net'i (aşama 1: doku haritası, "
        "aşama 2: RGB + doku ile ikili bölütleme), 1024×1024 giriş, SegFormer ile yüz ROI maskelemesi.",
        "Baseline ve seçim: akne için CE modeli ve tarihsel tahmin tekrarı (145/145), göz altı için çoğunluk sınıfı "
        "baseline'ı ve DINOv2, topluluk, TTA, gürültüye duyarlı eğitim gibi alternatifler, kırışıklık için V2 "
        "(eşik+TTA), V3 (U-Net+Swin topluluk), V4 (kısmi ince ayar) ve V5 (tam çözünürlük ince ayar) adayları aynı "
        "geliştirme bölünmesinde karşılaştırılmıştır. Önceden tanımlı kabul kriterini geçemeyen adaylar "
        "seçilmemiştir.",
        "Triyaj katmanı (hastalık sınıflandırıcısı değildir): kalite yetersizse 'retake', model belirsizse "
        "'limited' (öneri yalnız profile dayanır), 'very severe' akne gibi kapsam dışı durumda 'refer_dermatologist', "
        "aksi halde 'proceed'. Öneri motoru: zorunlu filtreler → ihtiyaç/içerik (50), profil/hedef (25), rutin "
        "kategorisi (15), tercih (10) puanı → deterministik sıralama → sabah/akşam rutini (güneş koruyucu yalnız "
        "sabah). RAG: her doğrulanmış ürün kaydı bir kaynak belgesine dönüştürülür, cümle sınırlarında parçalanır, "
        "çok dilli bir cümle gömme modeliyle (paraphrase-multilingual-MiniLM-L12-v2, 384 boyut) [11], [12] "
        "indekslenir; kullanıcı Türkçe sorsa da İngilizce ürün kayıtları anlamca eşleşir. LLM sağlayıcıdan bağımsız "
        "bir arayüzle (Gemini, OpenAI, Anthropic) çağrılır; gecikme, token, maliyet, atıf oranı ve güvenlik bayrağı "
        "kaydedilir.",
        "LLM seçim ölçütleri: (1) maliyet – proje kuralı gereği ücretli servis kullanılmamış, Google AI Studio "
        "ücretsiz anahtarıyla erişilebilen Gemini ailesi seçilmiştir; OpenAI ve Anthropic ücretli anahtar "
        "gerektirdiğinden aynı arayüzle desteklenip çalıştırılmamıştır; (2) gecikme – mobil kullanım için birkaç "
        "saniyenin altı; (3) Türkçe üretim ve atıf kuralına uyum; (4) güvenlik denetimini geçme oranı. Aday "
        "Gemini modelleri aynı senaryo ve kaynaklarla ölçülmüş (Bölüm sonuçlar), seçim bu ölçüme dayandırılmıştır. "
        "LLM yalnızca ifade üretir: ürün seçimi, sıralama ve güvenlik kararları kural motorundadır.",
        "Kütüphaneler: PyTorch, torchvision, timm 1.0.31, transformers, OpenCV, FastAPI, SQLAlchemy 2, Alembic, "
        "pgvector, Flutter 3. Model eğitimleri GPU ortamında (NVIDIA Tesla T4) yapılmıştır; çıkarım sunucuda CPU "
        "üzerinde de çalışmaktadır.",
    ],
    "[Deney tasarımı, tekrar sayısı / seed yaklaşımı, metrikler, istatistiksel testler ve başarı ölçütlerini "
    "yazınız.]": [
        "Model deneyleri: Her görevde aday modeller aynı veri bölünmesi, aynı ön işleme ve aynı metriklerle "
        "karşılaştırılmış; model seçimi doğrulama kümesinde önceden belirlenen birincil metrikle yapılmış ve nihai "
        "performans resmi/bağımsız test kümesinde bir kez raporlanmıştır. Güven aralıkları bootstrap ile "
        "(akne: görüntü düzeyi; göz altı: kimlik düzeyi; kırışıklık: görüntü düzeyi) hesaplanmıştır.",
        "Metrikler: akne için doğruluk, makro F1, ağırlıklı F1, dengeli doğruluk, karesel ağırlıklı kappa (QWK), "
        "ortalama mutlak derece hatası ve karışıklık matrisi; göz altı için doğruluk, makro F1, pozitif sınıf "
        "precision/recall/F1, özgüllük, ROC-AUC, ortalama hassasiyet, Brier skoru ve ECE; kırışıklık için makro/"
        "mikro Dice, IoU, clDice, precision, recall ve çıkarım süresi. Piksel doğruluğu arka plan baskınlığı "
        "nedeniyle yanıltıcı olduğundan birincil metrik olarak kullanılmamıştır.",
        "Öneri deneyi (A/B/C): sabit tohum (seed = 2209) ile 30 sentetik senaryo (sentetik profil + sentetik "
        "görüntü bulgusu) üretilmiş; A = yalnız profil, B = yalnız görüntü, C = çok modlu kollar aynı katalog "
        "sürümü (2026.12-v1, 100 ürün) ve aynı kural sürümüyle çalıştırılmıştır. Otomatik metrikler: zorunlu kısıt "
        "ihlal oranı (rutindeki ürünlerden alerji/bütçe/hassasiyet kısıtını ihlal edenlerin oranı), ihtiyaç "
        "karşılama oranı (senaryonun gerçek ihtiyaçlarından rutindeki en az bir ürünce hedeflenenlerin oranı) ve "
        "cilt tipi uyumu. 90 çıktı için kör uzman değerlendirme formu (kol bilgisi gizli) üretilmiştir.",
        "Başarı ölçütleri: H3 için kısıt ihlali %0; H4 için atıfsız/tıbbi ifade içeren LLM çıktısının kullanıcıya "
        "ulaşmaması (otomatik testlerle doğrulanır); model hedefleri için önerideki %95 doğruluk araştırma hedefi.",
    ],
    "[Deneyleri veya geliştirilen sistemin test adımlarını sıralı ve tekrarlanabilir biçimde açıklayınız.]": [
        "1) Model eğitimleri ve testleri ekip tarafından GPU ortamında yürütülmüş, ağırlıklar SHA-256 özetleriyle "
        "dondurulmuştur. Sunucudaki yükleyiciler ağırlık dosyasının özetini doğrulamadan modeli çalıştırmaz.",
        "2) Katalog içe aktarma: `python -m app.cli.import_catalog database/seed/product_catalog_100_cleaned.csv "
        "--version 2026.12-v1 --freeze` → 100 kabul, 0 ret.",
        "3) A/B/C deneyi: `python eval/abc_eval.py --out docs/evaluation` → abc_results.csv, abc_summary.json, "
        "expert_sheet.csv.",
        "4) Otomatik testler: sunucu tarafında 61 birim/entegrasyon testi (kimlik doğrulama, profil, analiz "
        "saklama, katalog doğrulama, öneri motoru, triyaj, RAG, LLM guard, asistan) ve mobil tarafta 5 widget "
        "testi (uçtan uca kullanıcı yolculuğu dahil) başarıyla geçmektedir; GitHub Actions ile her değişiklikte "
        "çalıştırılır.",
        "5) Uçtan uca demo: Docker ile PostgreSQL başlatılır, `scripts/run_local.sh` ile gerçek modellerle sunucu "
        "açılır, mobil uygulama (web veya emülatör) üzerinden kayıt → profil → fotoğraf → analiz → rutin → "
        "açıklama → asistan akışı izlenir.",
    ],
    "[Planlanan yöntem/takvimden sapma olduysa nedeni ve çözümünü belirtiniz. B planı uygulandıysa açıklayınız.]": [
        "Akne lezyon tespiti: öneride lezyon kutusu tespiti ve şiddet sınıflandırması ayrı hedeflerdi. V1'de "
        "şiddet sınıflandırması dondurulmuş, lezyon tespiti V2'ye bırakılmıştır; uygulama V1'de lezyon konumu "
        "göstermediğini açıkça belirtir.",
        "Kırışıklık modelinde dört iyileştirme adayı (V2–V5) önceden belirlenen kabul kriterini sağlayamadığından "
        "resmi V1 hattı korunmuştur (B planı). Göz altı modelinde gürültüye duyarlı eğitim deneyi terfi kapısını "
        "geçemediğinden ilk temiz ConvNeXt-Tiny kontrol noktası seçilmiştir.",
        "%95 doğruluk araştırma hedefine üç görevde de ulaşılamamıştır; sonuçlar bu durum gizlenmeden "
        "raporlanmıştır. Öneride MediaPipe ile yüz işaret noktası çıkarımı planlanmıştı; V1'de yüz bölgesi, kırışıklık "
        "sürümünün parçası olan SegFormer yüz ayrıştırıcısıyla belirlenmektedir.",
        "İçerik eşleştirme kuralları (ihtiyaç → içerik tablosu) sanayi danışmanı onayı olmadan doldurulmamıştır; "
        "V1'de ihtiyaç eşleşmesi ürün kayıtlarındaki doğrulanmış hedef alanlarına dayanır.",
    ],
    "[Etik kurul / kişisel veri / veri lisansı durumu; üretken yapay zekâ araçları kullanıldıysa kapsamı; kod, "
    "veri ve deneylerin tekrarlanabilirliğini sağlayan unsurlar.]": [
        "Projede gerçek kullanıcı fotoğrafı toplanmamış, etik kurul gerektiren insan katılımlı veri toplama "
        "yapılmamıştır. ACNE04, CelebA ve FFHQ-Wrinkle araştırma amaçlı kullanım koşullarıyla kullanılmış; veri "
        "setleri ve model ağırlıkları GitHub'a yüklenmemiş, yalnızca yetkili proje çalışma alanında tutulmuştur. "
        "Ticari kullanım izinleri ayrıca değerlendirilmelidir.",
        "Üretken yapay zekâ kullanımı: (a) Ürün içinde, LLM yalnızca doğrulanmış kaynaklara atıflı açıklama ve "
        "soru-cevap için kullanılır; API anahtarları kodda tutulmaz, sağlayıcı ortam değişkeniyle seçilir. (b) "
        "Geliştirme sürecinde kod yazımı, test ve dokümantasyon için yapay zekâ destekli kodlama asistanı "
        "kullanılmıştır; çıktılar ekip tarafından incelenmiş ve testlerle doğrulanmıştır. Model sonuçları ekip "
        "tarafından yürütülen deneylerden alınmıştır.",
        "Tekrarlanabilirlik: kaynak kod ve deney betikleri GitHub'da; ağırlıklar SHA-256 ile doğrulanır; katalog "
        "sürümü dondurulur; kural sürümü her öneriyle kaydedilir; A/B/C deneyi sabit tohumla yeniden üretilebilir; "
        "veri tabanı şeması Alembic göçleriyle sürümlenir.",
    ],
    "[Ana sonuç tablosu / grafikler / karışıklık matrisi / hata analizi vb.]": [
        "Tablo B'de üç görüntü modelinin nihai test sonuçları, Şekil 2'de baseline/aday karşılaştırmaları, "
        "Şekil 3'te akne modelinin karışıklık matrisi verilmiştir. Akne modelinde bağımsız testte doğruluk %95 "
        "güven aralığı %72,0–%81,8, makro F1 aralığı %68,9–%81,2'dir; derece dışı büyük hata (iki ve daha fazla "
        "seviye) gözlenmemiş, tüm tahminler bir derece içinde kalmıştır. Göz altı modelinde kimlik düzeyinde "
        "bootstrap ile doğruluk %84,8–%86,4 ve makro F1 %77,3–%79,2 aralığındadır; kalibrasyon hatası (ECE) "
        "0,0185'tir. Kırışıklık modelinde Dice %95 güven aralığı %62,2–%66,3, ortalama çıkarım süresi T4 GPU'da "
        "349 ms'dir.",
        f"A/B/C deneyi (Şekil 4): yalnız görüntü kolunda (B) rutindeki ürünlerin "
        f"{pct(B['constraint_violation_rate'])}'i en az bir zorunlu kısıtı ihlal etmiş ve 30 senaryonun "
        f"{B['scenarios_with_violation']}'unda ihlal görülmüştür; A ve C kollarında ihlal "
        f"{pct(C['constraint_violation_rate'])}'dır. İhtiyaç karşılama A'da {pct(A['mean_need_coverage'])}, B'de "
        f"{pct(B['mean_need_coverage'])}, C'de {pct(C['mean_need_coverage'])}; cilt tipi uyumu A'da "
        f"{pct(A['mean_skin_type_match'])}, B'de {pct(B['mean_skin_type_match'])}, C'de "
        f"{pct(C['mean_skin_type_match'])} olarak ölçülmüştür.",
        "RAG + LLM asistanı (Gemini 3.5 Flash-Lite, 15.12.2026): 100 ürünlük katalog 100 kaynak belgesi olarak "
        "indekslenmiş; üç kozmetik soru (yağlı/akneli cilt temizleyicisi, göz altı ürünleri, niasinamid içeren "
        "serum) kaynak atıflı olarak cevaplanmış, cümlelerin tamamı atıflı (atıf oranı 1,0) ve güvenlik bayrağı "
        "olmadan üretilmiştir; gecikme 0,6–2,3 s, istek başına yaklaşık 1.000 giriş ve 120–180 çıkış tokenı. "
        "Tıbbi soru (enfeksiyon/ilaç) LLM'e gönderilmeden güvenlik reddiyle karşılanmıştır.",
        "RAG arama değerlendirmesi (eval/rag_eval.py): 100 ürünlük katalog üzerinde ekipçe yazılmış 24 sorgu "
        "(12 Türkçe, 12 İngilizce); doğru cevap modelden değil katalogdaki kategori/hedef/cilt tipi alanlarından "
        "tanımlanmıştır. Önceki varsayılan sözcüksel hashing yöntemi Türkçe sorgularda P@5 0,30, MRR 0,55; İngilizce "
        "MiniLM-L6 P@5 0,27, MRR 0,48; çok dilli MiniLM-L12 P@5 0,57, MRR 0,65 vermiştir. İngilizce sorgularda üç "
        "yöntem benzerdir (P@5 0,77–0,78, ilk 5'te isabet %100). Bu nedenle çok dilli model varsayılan yapılmıştır.",
        "LLM model karşılaştırması (eval/llm_eval.py, 8 sentetik senaryo × 3 model, aynı kaynaklar ve 600 token "
        "sınırı): gemini-3.1-flash-lite açıklamaların %87,5'ini denetimden geçirerek göstermiş (medyan 1,9 s, "
        "ortalama atıf oranı 0,79); gemini-3.5-flash-lite %62,5 (medyan 2,2 s, atıf oranı 0,83; 3 çağrı servis "
        "hatası nedeniyle yedek metne düşmüş); gemini-3.5-flash ise aynı token sınırında yalnızca ~20 token "
        "döndürmüş ve hiçbir açıklama gösterilmemiştir. Hiçbir modelde güvenlik ihlali olmamıştır; denetimi "
        "geçemeyen her durumda kullanıcıya kural tabanlı metin gösterilmiştir. 8 senaryo küçük bir örneklemdir; "
        "sonuçlar yön göstericidir. Bu ölçüme göre uygulamanın varsayılan modeli gemini-3.1-flash-lite yapılmıştır.",
        "Mobil uçtan uca test (iOS simülatörü, iPhone 17 Pro Max, 15.12.2026): Flutter uygulaması yerel API'ye "
        "bağlanarak kayıt/giriş, cilt profili, galeriden fotoğraf seçimi, kalite kontrolü, üç görüntü modeliyle "
        "analiz, rutin oluşturma ve kaynaklı açıklama adımlarıyla çalıştırılmıştır. Test görüntüsü olarak GAN ile "
        "üretilmiş, gerçek bir kişiye ait olmayan bir yüz kullanılmış; görüntü depoya eklenmemiştir. Bu görüntüde "
        "akne 'hafif', kırışıklık alanı %3 ve göz altı torbası olasılığı %68 bulunmuş; kural "
        "motoru doğrulanmış katalogdan sabah 6 adımlı ve akşam 5 adımlı rutin üretmiştir. Uygulama; alt gezinme "
        "çubuklu (Ana sayfa, Rutinim, Asistan, Hesabım) bir ana sayfa, son analiz özeti, rutin ve profil kartları, "
        "hızlı erişim menüsü, hesap/analiz geçmişi ve çıkış ekranlarıyla tam bir mobil uygulama akışına sahiptir. Bu tek görüntü sonucu bir "
        "doğruluk ölçümü değildir; telefon fotoğraflarında doğrulama test aşamasına bırakılmıştır. Test sırasında "
        "LLM açıklamasının rutin dışındaki katalog ürünlerine atıf yapabildiği görülmüş ve kaynak seçimi yalnızca "
        "kural motorunun seçtiği ürünlerle sınırlandırılmıştır. Model, birleşik "
        "atıfları ([S2, S3]) ilk denemede denetimden geçemediği için atıf normalizasyonu eklenmiştir. Bu küçük "
        "bir işlevsellik testidir; daha geniş LLM değerlendirmesi test aşamasına planlanmıştır.",
        "Güncelleme (16.12.2026): kırışıklık U-Net'inin Apple MPS (GPU) üzerinde çalıştırılmasıyla tam analiz "
        "süresi yerel makinede CPU'daki 40–60 saniyeden yaklaşık 2,5–3 saniyeye inmiş, maskeler değişmemiştir. "
        "Serbest lisanslı birkaç stok portre ile yapılan işlevsel denemede kapı; aşağı bakan, yan dönük ve gözlüklü "
        "görüntüleri reddetmiş, cepheden çekilmiş görüntüleri kabul etmiştir. Bu görüntüler rapora ve depoya "
        "eklenmemiştir; bu deneme bir doğruluk ölçümü değildir. Ürün kartlarındaki görseller, 98 ürünün 67'sinde "
        "doğrulanmış kaynak sayfasındaki üretici görselinden alınmış; diğerlerinde kategori simgesi kullanılmıştır. "
        "Rutin, adım adım ilerleyen bir zaman çizelgesi olarak gösterilir (temizleme → bakım → serum → göz → "
        "nemlendirme → güneş koruma); 'Neden bu ürünler?' bölümü her adım için açılır bir kutu sunar ve gerekçe, "
        "ürünün doğrulanmış etken maddeleri ve kullanım talimatından oluşur. Düşük banttaki (0–24) kırışıklık skoru "
        "artık bakım ihtiyacı sayılmaz. Asistan aynı sohbetteki önceki soruları, kullanıcının cilt profilini, son "
        "analiz skorlarını ve mevcut rutinini bağlam olarak alır; 'bana hangisi uygun?' gibi takip sorularını "
        "kaynaklardaki ürünler arasından profile göre yanıtlar, kaçınılan içerikleri önermez. Profil, analiz veya "
        "rutin eksikse cevapla birlikte ilgili ekrana (profil formu, yüz analizi, rutin oluşturma) yönlendiren "
        "düğmeler gösterilir. Kaynak dışı ürün uydurma ve tıbbi soru yasağı değişmemiştir.",
    ],
    "[Sonuçlar ne anlama geliyor? Hangi yöntem neden daha iyi/kötü? Beklenmeyen bulgular var mı?]": [
        "Akne modelinde iç doğrulamadan (%84,1) bağımsız teste (%77,1) düşüş, doğrulama kümesinin geliştirme "
        "sırasında tekrar kullanılmasının beklenen sonucudur ve bağımsız test değerinin raporlanmasının önemini "
        "göstermektedir. Hataların tamamının komşu derece karışıklığı olması (QWK 0,86), sıralı şiddet yapısının "
        "öğrenildiğini; 'Severe' sınıfındaki düşük duyarlılık (%58,1) ise az örnekli sınıf zorluğunu göstermektedir.",
        "Göz altı modelinde makro F1'in çoğunluk baseline'ının (%44,4) çok üzerinde olması, dengesiz veride "
        "anlamlı bir ayrım öğrenildiğini; düşük ECE değeri kalibrasyonun başarılı olduğunu gösterir. Kırışıklık "
        "modelinde %99,6 piksel doğruluğu arka plan baskınlığından kaynaklandığı için asıl gösterge Dice'tır; "
        "geliştirmeden teste ~7,8 puanlık düşüş, ince kırışıklıkların zor olduğunu ve dış doğrulama gerektiğini "
        "göstermektedir.",
        "A/B/C sonucunda yalnız görüntüye dayalı yaklaşım ihtiyaçları en geniş biçimde karşılasa da kullanıcının "
        "alerji, bütçe ve hassasiyet bilgisini bilmediği için yüksek oranda güvenli olmayan öneri üretmektedir. "
        "Çok modlu yaklaşım bu ihlali tamamen ortadan kaldırırken yalnız profile göre ihtiyaç karşılamayı "
        "artırmıştır. Beklenmeyen bulgu, C'nin ihtiyaç karşılamasının B'den düşük olmasıdır; bunun nedeni zorunlu "
        "filtrelerin bazı ihtiyaçları karşılayan ürünleri elemesidir. Bu, güvenliğin kapsama karşı bilinçli "
        "olarak önceliklendirildiğini gösteren bir ödünleşimdir.",
        "RAG tarafında asıl kazanç Türkçe sorgulardadır: sözcüksel yöntem Türkçe soruyu İngilizce ürün kaydıyla "
        "eşleyemediği için ilgisiz ürünler getirmektedir; çok dilli model ise anlamsal eşleştirmeyle isabeti yaklaşık "
        "iki katına çıkarmıştır. LLM tarafında daha büyük modelin daha iyi olacağı beklentisi doğrulanmamıştır: "
        "gemini-3.5-flash muhtemelen çıktı bütçesini iç akıl yürütmeye harcadığından kısa ve atıfsız cevap üretmiş, "
        "denetimden geçememiştir (bu yorum doğrulanmamıştır; adil bir karşılaştırma için model başına ayar "
        "gerekir). Hafif modeller hem daha hızlı hem de atıf kuralına daha uyumludur. Denetim katmanı her durumda "
        "güvenli yedeğe döndüğü için model hataları kullanıcıya ulaşmamıştır.",
    ],
    "[Veri, yöntem, genellenebilirlik, performans veya uygulama sınırlılıklarını açıkça belirtiniz.]": [
        "Veri: üç veri seti birbirinden bağımsızdır ve aynı kişilere ait eşleştirilmiş kayıt içermez; A/B/C deneyi "
        "sentetik senaryolarla yapılmıştır ve gerçek kullanıcı başarısı olarak yorumlanamaz. Akne testinde hasta "
        "düzeyinde bağımsızlık kanıtlanamamış, tüm yakın kopyalar dışlanamamıştır. CelebA etiketinde gürültü adayları "
        "manuel olarak doğrulanmamıştır.",
        "Genellenebilirlik: modeller araştırma veri setlerinin çekim koşullarında değerlendirilmiştir; telefon "
        "selfie'lerinde doğrulanmış performans iddia edilmez. Uygulamadaki selfie → model kırpma adaptörü "
        "(yüz kutusu tabanlı) araştırma ön işlemesinin (CelebA/FFHQ hizalama) birebir karşılığı değildir; bu nedenle "
        "her gerçek analizde 'ön işleme doğrulanmadı' gerekçesi kullanıcıya gösterilir. Demografik/cilt tonu "
        "bazında performans analizi yapılmamıştır [10].",
        "RAG/LLM: arama ve model karşılaştırmaları küçük, ekipçe yazılmış sorgu ve sentetik senaryolarla yapılmıştır; "
        "bilgi tabanı yalnız ürün kayıtlarından oluşur (bilimsel kılavuz içermez); ücretli sağlayıcılar "
        "çalıştırılmamıştır.",
        "Yöntem: akne modeli olasılıkları kalibre değildir; triyaj eşikleri geçicidir (v0.1.0-provisional). "
        "İhtiyaç → içerik kural tablosu sanayi danışmanı onayı beklemektedir. Uzman ve sanayi değerlendirmesi "
        "test ve doğrulama aşamasına planlandığından bu raporda yalnız otomatik metrikler yer almaktadır. Hesaplama: kırışıklık modeli 1024×1024 çözünürlükte CPU'da birkaç saniye sürebilir.",
    ],
    "[Projenin ulaştığı temel sonuç, katkı ve sonraki adımlar.]": [
        "DermaCare V1, üç gerçek eğitilmiş görüntü modeli, 100 doğrulanmış ürünlük veri tabanı, kısıt ihlali "
        "%0 olan kural motoru, kaynak atıflı RAG + LLM açıklama/asistan modülü ve uçtan uca mobil uygulamayla "
        "çalışan bir araştırma prototipi olarak tamamlanmıştır. Kontrollü deney, çok modlu yaklaşımın yalnız görüntü "
        "yaklaşımına göre güvenliği belirgin biçimde artırdığını göstermiştir.",
        "Projenin geliştirme aşaması bu raporla tamamlanmıştır. Bir sonraki aşama test ve doğrulama sürecidir: "
        "hazırlanan kör değerlendirme formu ile en az iki uzmanın puanlaması, sanayi kuruluşu (ANSE) ile saha "
        "değerlendirmesi ve bu bulgulara göre model ve kuralların iyileştirilmesi.",
        "TÜBİTAK 2209-B desteği ile V2 planı (RAG/LLM): Destek alınması hâlinde test aşamasıyla birlikte RAG "
        "ve LLM katmanı üç adımda güncellenecektir. (a) Bilgi tabanının zenginleştirilmesi: ürün kayıtlarına ek "
        "olarak INCI içerik açıklamaları, üretici güvenlik/kullanım belgeleri ve lisansı uygun dermatoloji "
        "kılavuzları kaynak olarak eklenecek; her kaynak sürüm, erişim tarihi ve doğrulama durumuyla tutulacak, "
        "doğrulanmamış kaynak indekslenmeyecektir. (b) Arama kalitesi: sözcüksel + anlamsal hibrit arama, yeniden "
        "sıralayıcı ve uzman/ANSE ile doğrulanmış Türkçe soru seti üzerinde recall@k ve atıf doğruluğu ölçümü. "
        "(c) Ücretli LLM karşılaştırması: OpenAI ve Anthropic modelleri, mevcut sağlayıcıdan bağımsız arayüz ve "
        "eval/llm_eval.py ile aynı senaryolarda; gösterilme oranı, atıf oranı, güvenlik, gecikme ve istek başı "
        "maliyet ölçütleriyle karşılaştırılacak, uzman kör değerlendirmesine LLM açıklamalarının anlaşılırlığı ve "
        "doğruluğu da eklenecektir. Ücretli API kullanımı yalnız bütçe onayından sonra, kişisel veri "
        "gönderilmeden (yalnız ürün kaynakları ve anonim bulgular) yapılacaktır. Bu adımlar henüz "
        "gerçekleştirilmemiştir.",
        "Sonraki adımlar (V2): (1) akne lezyon tespit modelinin eklenmesi; (2) MediaPipe tabanlı hizalama ile "
        "selfie ön işlemesinin doğrulanması ve etik izinli küçük bir dış doğrulama kümesi; (3) uzman kör "
        "değerlendirmesinin (≥2 uzman, 90 çıktı) tamamlanması ve değerlendiriciler arası uyumun raporlanması; "
        "(4) sanayi danışmanıyla ihtiyaç–içerik ve uyumsuz içerik çifti kurallarının dondurulması; (5) bilimsel "
        "kaynaklardan (kılavuzlar, içerik veri tabanları) doğrulanmış bilgi tabanının genişletilmesi; (6) kırışıklık "
        "modelinin hafifletilmesi ve mobil cihazda çıkarım; (7) RAG/LLM güçlendirme: test aşamasında uzman ve ANSE "
        "ile doğrulanmış soru seti, sözcüksel + anlamsal hibrit arama ve yeniden sıralayıcı (reranker), içerik "
        "(INCI) ve kılavuz belgelerinin bilgi tabanına eklenmesi, model başına ayarlanmış daha geniş LLM "
        "karşılaştırması ve LLM-hakem ile otomatik atıf doğruluğu ölçümü; V2'de bütçe onayıyla OpenAI/Anthropic "
        "karşılaştırması ve veri gizliliği için yerel açık kaynak model değerlendirmesi.",
    ],
    "[Sanayi probleminin ne ölçüde çözüldüğü, prototip/ürün/süreç çıktısı, kuruluşa olası katkı ve "
    "uygulanabilirlik. 2209-A için bu başlığı siliniz.]": [
        "Sanayi problemi, farklı üreticilere ait ürünlerin kullanıcı ihtiyacı, içerik ve üretici uyarıları üzerinden "
        "ortak ve izlenebilir kurallarla değerlendirilmesidir. Geliştirilen veri tabanı yapısı (ürün, INCI içerik, "
        "hedef, cilt tipi, uyarı, fiyat, kaynak ve doğrulama alanları; sürümlü katalog) ve içe aktarma doğrulayıcısı "
        "marka bağımsızdır ve yeni ürünler eklendiğinde aynı kurallarla çalışır.",
        "Kuruluşa olası katkılar: ürün portföyünün ihtiyaç ve içerik bazında eşleştirilmesi, alerji/hassasiyet "
        "kısıtlarının otomatik uygulanması, öneri gerekçelerinin (puan bileşenleri, eleme nedenleri, kaynak "
        "atıfları) müşteriye ve uzmanlara şeffaf sunulması. Sanayi danışmanının değerlendirmesiyle kural "
        "tablolarının dondurulması ve pilot kullanım, V2 kapsamındaki uygulanabilirlik adımlarıdır.",
        "Sanayi danışmanı kuruluş ANSE Sağlık, Biruni Teknopark (Zeytinburnu, İstanbul) bünyesinde faaliyet gösteren; "
        "beşeri ve veteriner ilaç, kozmetik, gıda ve gıda takviyesi alanlarında patent araştırmasından ruhsatlandırmaya "
        "kadar sözleşmeli Ar-Ge, formülasyon ve danışmanlık hizmeti veren bir firmadır (an-se.com; "
        "biruniteknopark.com/anse-saglik). Bu profil, projenin kozmetik içerik–ihtiyaç eşleştirme kuralları, "
        "üretici uyarılarının yorumlanması ve ürün kategorisi tanımları için doğrudan uzmanlık sağlar. Test "
        "aşamasında ANSE ile (1) ihtiyaç → içerik ve uyumsuz içerik çifti tablolarının gözden geçirilip "
        "dondurulması, (2) kör uzman formu ile rutin önerilerinin puanlanması, (3) katalog alanlarının firma "
        "portföyüne uyarlanabilirliğinin değerlendirilmesi planlanmaktadır. Bu değerlendirmeler henüz "
        "yapılmamıştır; raporda sonuç olarak sunulmamaktadır.",
    ],
    "[1] Yazar(lar), “Makale başlığı,” Dergi/Konferans, cilt, sayı, sayfa, yıl, DOI.\n[2] ...": [
        "[1] X. Wu, N. Wen, J. Liang, Y.-K. Lai, D. She, M.-M. Cheng ve J. Yang, “Joint acne image grading and "
        "counting via label distribution learning,” Proc. IEEE/CVF ICCV, 2019, s. 10642–10651.",
        "[2] J. Moon, H. Choi, M. Lee ve diğ., “Facial wrinkle segmentation for cosmetic dermatology: Pretraining "
        "with texture map-based weak supervision,” arXiv:2408.10060, 2024. Kod: "
        "https://github.com/labhai/ffhq-wrinkle-dataset (erişim: 15.12.2026).",
        "[3] Z. Liu, P. Luo, X. Wang ve X. Tang, “Deep learning face attributes in the wild,” Proc. IEEE ICCV, "
        "2015, s. 3730–3738.",
        "[4] Z. Liu, H. Mao, C.-Y. Wu, C. Feichtenhofer, T. Darrell ve S. Xie, “A ConvNet for the 2020s,” Proc. "
        "IEEE/CVF CVPR, 2022, s. 11976–11986.",
        "[5] O. Ronneberger, P. Fischer ve T. Brox, “U-Net: Convolutional networks for biomedical image "
        "segmentation,” MICCAI, 2015, s. 234–241.",
        "[6] E. Xie, W. Wang, Z. Yu, A. Anandkumar, J. M. Alvarez ve P. Luo, “SegFormer: Simple and efficient "
        "design for semantic segmentation with transformers,” NeurIPS, 2021.",
        "[7] J. Dinu, “face-parsing (SegFormer) model,” Hugging Face. https://huggingface.co/jonathandinu/"
        "face-parsing (erişim: 15.12.2026).",
        "[8] J. Platt, “Probabilistic outputs for support vector machines and comparisons to regularized "
        "likelihood methods,” Advances in Large Margin Classifiers, MIT Press, 1999.",
        "[9] P. Lewis ve diğ., “Retrieval-augmented generation for knowledge-intensive NLP tasks,” NeurIPS, 2020.",
        "[10] R. Daneshjou, K. Vodrahalli, R. A. Novoa ve diğ., “Disparities in dermatology AI performance on a "
        "diverse, curated clinical image set,” Science Advances, c. 8, s. 32, eabq6147, 2022, "
        "doi: 10.1126/sciadv.abq6147.",
        "[11] N. Reimers ve I. Gurevych, “Sentence-BERT: Sentence embeddings using Siamese BERT-networks,” "
        "Proc. EMNLP-IJCNLP, 2019, s. 3982–3992.",
        "[12] N. Reimers ve I. Gurevych, “Making monolingual sentence embeddings multilingual using knowledge "
        "distillation,” Proc. EMNLP, 2020, s. 4512–4525.",
    ],
}

FIGURES = {
    # placeholder-key -> list of (image, caption) inserted after the section's text
    "[Mümkünse bir mimari diyagramı veya işlem akışı ekleyiniz.]": [
        ("architecture.png", "Şekil 1. DermaCare V1 uçtan uca sistem mimarisi.")
    ],
    "[Ana sonuç tablosu / grafikler / karışıklık matrisi / hata analizi vb.]": [
        ("cv_results.png", "Şekil 2. Görüntü modellerinin baseline/aday ve test karşılaştırması."),
        ("acne_final_confusion_matrix.png", "Şekil 3. Akne V13 modelinin bağımsız test karışıklık matrisi (n=275)."),
        ("abc_comparison.png", "Şekil 4. A/B/C öneri karşılaştırması (30 sentetik senaryo)."),
        ("sim2_screens.jpg", "Şekil 5. iOS simülatöründe uçtan uca test: karşılama, ana sayfa, analiz sonuçları, kaynaklı "
         "açıklama ve asistan "
         "(GAN ile üretilmiş, gerçek bir kişiye ait olmayan test yüzü)."),
        ("sim3_screens.jpg", "Şekil 6. Güncel sürüm (16.12.2026): yüz içermeyen fotoğrafın kalite kapısında reddi, "
         "ortak 0–100 skor ve bölgesel özet, öncelikli 3 ürün ve ürün görselli zaman çizelgesi biçiminde sabah rutini "
         "(yüz içeren fotoğraf alanı gizlilik için şekle alınmamıştır)."),
        ("sim4_screens.jpg", "Şekil 7. Rutin adımı başına açılır gerekçe kutuları (etken madde ve kullanım) ve önceki soruyu "
         "hatırlayıp kullanıcının cilt profiline göre kaynaklı cevap veren asistan."),
    ],
}

TABLES_AFTER = {
    "[Veri seti ve hazırlama sürecini açıklayınız. Gerekli tablo/şekilleri ekleyiniz.]": (
        "Tablo A. Görüntü veri setleri ve bölünmeler.",
        [
            ["Görev", "Veri seti", "Etiket", "Eğitim", "Doğrulama", "Test"],
            ["Akne şiddeti", "ACNE04 (fold 0)", "4 sınıf", "820", "145", "275 (sızıntı taramalı)"],
            ["Göz altı torbası", "CelebA Clean V2", "İkili", "161.750", "9.857 + 9.658 kal.", "19.962"],
            ["Kırışıklık", "FFHQ-Wrinkle", "Piksel maskesi", "720", "180", "100"],
        ],
    ),
    "[Ana sonuç tablosu / grafikler / karışıklık matrisi / hata analizi vb.]": (
        "Tablo B. Nihai test sonuçları (dondurulmuş modeller).",
        [
            ["Model", "Test", "Birincil metrik", "Diğer metrikler"],
            ["Akne V13 ConvNeXt-T", "275 görüntü", "Doğruluk %77,1", "Makro F1 %75,5 · QWK 0,860 · MAE 0,229"],
            ["Göz altı ConvNeXt-T", "19.962 görüntü", "Makro F1 %78,3",
             "Doğruluk %85,6 · AUC %90,8 · Recall %68,1 · ECE 0,019"],
            ["Kırışıklık U-Net V1", "100 görüntü", "Makro Dice %64,3", "IoU %48,1 · clDice %71,6 · 349 ms (T4)"],
            ["Öneri motoru (C)", "30 senaryo", "Kısıt ihlali %0",
             f"İhtiyaç karşılama {pct(C['mean_need_coverage'])} · cilt tipi uyumu {pct(C['mean_skin_type_match'])}"],
        ],
    ),
}


def _insert_after(par, text=None, style=None):
    new = deepcopy(par._p)
    for r in list(new):
        if r.tag.endswith("}r") or r.tag.endswith("}hyperlink"):
            new.remove(r)
    par._p.addnext(new)
    from docx.text.paragraph import Paragraph

    p = Paragraph(new, par._parent)
    if style:
        p.style = style
    if text is not None:
        run = p.add_run(text)
        run.font.size = Pt(11)
    return p


def _table_after(doc, par, caption, rows):
    cap = _insert_after(par, caption)
    cap.runs[0].bold = True
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = doc.tables[1].style
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            cell = t.cell(i, j)
            cell.text = v
            for r in cell.paragraphs[0].runs:
                r.font.size = Pt(9)
                r.bold = i == 0
    cap._p.addnext(t._tbl)
    from docx.text.paragraph import Paragraph

    spacer = deepcopy(par._p)
    for r in list(spacer):
        if r.tag.endswith("}r"):
            spacer.remove(r)
    t._tbl.addnext(spacer)
    return Paragraph(spacer, par._parent)


def _figure_after(par, img, caption):
    p = _insert_after(par)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(FIG / img), width=Cm(15.5))
    c = _insert_after(p, caption)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.runs[0].italic = True
    c.runs[0].font.size = Pt(9.5)
    return c


def fill_tables(doc):
    g = doc.tables[0]
    vals = {
        "Proje Başlığı": "DermaCare: Çok Modlu Cilt Analizi ve Açıklanabilir Yapay Zekâ Tabanlı Kişiselleştirilmiş "
        "Cilt Bakım Öneri Sistemi",
        "Proje Ekibi": "Zahra Esparghami (230404904), Mohammadparsa Malek (230404929), Nardin Faridasl (230404956)",
    }
    for row in g.rows:
        k = row.cells[0].text.strip()
        if k in vals:
            row.cells[1].text = vals[k]

    wp = [
        ["İP1 Altyapı, mimari, veri modeli", "Kasım 2026", "23.11.2026", "Tamamlandı"],
        ["İP2 Ürün/içerik veri tabanı (≥100 ürün)", "Kasım 2026", "24.11.2026", "Tamamlandı (100 doğrulanmış)"],
        ["İP3 Akne şiddeti modeli", "Kasım–Aralık 2026", "06.12.2026", "Tamamlandı; lezyon tespiti V2'ye"],
        ["İP3 Kırışıklık bölütleme modeli", "Kasım–Aralık 2026", "01.12.2026", "Tamamlandı (V1 hattı korundu)"],
        ["İP3 Göz altı torbası modeli", "Kasım–Aralık 2026", "06.12.2026", "Tamamlandı"],
        ["İP4 Öneri motoru, triyaj, RAG + LLM", "Kasım–Aralık 2026", "15.12.2026", "Tamamlandı; kural tablosu "
         "danışman onayında"],
        ["İP5 Mobil uygulama ve entegrasyon", "Aralık 2026", "15.12.2026", "Tamamlandı (web/emülatör)"],
        ["İP6 A/B/C değerlendirme", "Aralık 2026", "15.12.2026", "Otomatik değerlendirme tamamlandı; uzman/sanayi "
         "değerlendirmesi test aşamasında"],
    ]
    t = doc.tables[1]
    tmpl = t.rows[1]._tr
    for r in list(t.rows)[1:]:
        t._tbl.remove(r._tr)
    for row in wp:
        tr = deepcopy(tmpl)
        t._tbl.append(tr)
        cells = t.rows[-1].cells
        for c, v in zip(cells, [row[0], row[1], row[2], "Proje ekibi", row[3]], strict=True):
            c.text = v

    goals = [
        ["H1 Üç görüntü modeli", "Resmi/bağımsız testte raporlama; %95 araştırma hedefi",
         "Akne %77,1 doğ.; göz altı %78,3 mF1; kırışıklık %64,3 Dice", "Kısmi (modeller tamam, %95 hedefi yok)"],
        ["H2 Ürün veri tabanı", "≥100 doğrulanmış ürün", "100 ürün, 0 ret, sürüm 2026.12-v1", "Tam"],
        ["H3 Güvenli öneri motoru", "Kısıt ihlali %0", "A ve C kollarında %0 (30 senaryo)", "Tam"],
        ["H4 RAG + LLM açıklama/asistan", "Atıfsız/tıbbi çıktı kullanıcıya ulaşmaz",
         "Guard + otomatik testler; kaynak atıflı cevaplar", "Tam"],
        ["H5 Mobil prototip", "Uçtan uca akış", "Kayıt→profil→analiz→rutin→asistan; 5 widget testi", "Tam"],
        ["H6 A/B/C karşılaştırma", "30 senaryo + ≥2 uzman kör puanlama",
         "Otomatik karşılaştırma tamam; uzman ve sanayi değerlendirmesi test aşamasına planlandı (form hazır)", "Tam (geliştirme aşaması)"],
    ]
    t = doc.tables[2]
    tmpl = t.rows[1]._tr
    for r in list(t.rows)[1:]:
        t._tbl.remove(r._tr)
    for row in goals:
        t._tbl.append(deepcopy(tmpl))
        for c, v in zip(t.rows[-1].cells, row, strict=True):
            c.text = v

    outs = {
        "Makale / Bildiri": ("Yok", "Yok", "—"),
        "Poster / Sunum": ("Final proje sunumu (10 dk)", "Tamamlandı", "Ders sunumu"),
        "Prototip / Uygulama": ("DermaCare V1 mobil uygulama + FastAPI sunucu", "Tamamlandı",
                                "https://github.com/zhrespar/dermacare"),
        "GitHub / Kaynak Kod": ("Kaynak kod, testler, deney betikleri, dokümantasyon", "Tamamlandı",
                                "https://github.com/zhrespar/dermacare"),
        "Veri Seti / Model": ("100 ürünlük doğrulanmış katalog (CSV); 3 dondurulmuş model (ağırlıklar yetkili "
                              "proje alanında)", "Tamamlandı", "database/seed/; ml/evaluation/"),
        "Patent / Faydalı Model": ("Yok", "Yok", "—"),
        "Yeni Proje / Yarışma": ("TÜBİTAK 2209-B başvurusu", "Tamamlandı", "Başvuru dosyası"),
        "Diğer": ("Yok", "Yok", "—"),
    }
    for row in doc.tables[3].rows[1:]:
        k = row.cells[0].text.strip()
        if k in outs:
            for c, v in zip(row.cells[1:], outs[k], strict=True):
                c.text = v

    t = doc.tables[4]
    for r in list(t.rows)[2:]:
        t._tbl.remove(r._tr)
    for c, v in zip(t.rows[1].cells, ["Bütçe kullanılmadı", "0,00", "0,00", "—",
                                     "Ücretsiz/açık kaynak araçlar ve mevcut donanım kullanıldı"], strict=True):
        c.text = v


def main(src, dst):
    doc = Document(src)
    fill_tables(doc)
    for par in list(doc.paragraphs):
        key = par.text.strip()
        if key not in SECTIONS:
            continue
        texts = SECTIONS[key]
        par.text = texts[0]
        last = par
        for t in texts[1:]:
            last = _insert_after(last, t)
        if key in TABLES_AFTER:
            cap, rows = TABLES_AFTER[key]
            last = _table_after(doc, last, cap, rows)
        for img, cap in FIGURES.get(key, []):
            last = _figure_after(last, img, cap)
    # The template's empty spacer paragraphs after placeholders are left as they are.
    doc.save(dst)
    print("saved", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
