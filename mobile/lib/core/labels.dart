// Turkish UI labels for API codes. Unknown codes are shown as-is so nothing is hidden.

const skinTypes = {'dry': 'Kuru', 'oily': 'Yağlı', 'combination': 'Karma', 'normal': 'Normal'};
const sensitivities = {'none': 'Hassas değil', 'mild': 'Biraz hassas', 'high': 'Çok hassas'};
const needs = {
  'acne_care': 'Akne bakımı',
  'wrinkle_care': 'Kırışıklık bakımı',
  'under_eye_care': 'Göz altı bakımı',
  'hydration': 'Nemlendirme',
  'sun_protection': 'Güneş koruması',
};
const categories = {
  'cleanser': 'Temizleyici',
  'treatment': 'Bakım ürünü',
  'serum': 'Serum',
  'eye': 'Göz kremi',
  'moisturizer': 'Nemlendirici',
  'sunscreen': 'Güneş kremi',
};
const severities = {'mild': 'Hafif', 'moderate': 'Orta', 'severe': 'Belirgin', 'very_severe': 'Çok belirgin'};
const regions = {
  'forehead': 'Alın',
  'cheek_left': 'Sol yanak',
  'cheek_right': 'Sağ yanak',
  'left_cheek': 'Sol yanak',
  'right_cheek': 'Sağ yanak',
  'nose': 'Burun',
  'chin': 'Çene',
  'under_eye_left': 'Sol göz altı',
  'under_eye_right': 'Sağ göz altı',
  'left_under_eye': 'Sol göz altı',
  'right_under_eye': 'Sağ göz altı',
};

/// Shared level bands of the 0-100 finding score (same for every model).
const levels = {'low': 'Düşük', 'medium': 'Orta', 'high': 'Yüksek', 'very_high': 'Çok yüksek'};
const qualityReasons = {
  'unsupported_format': 'Desteklenmeyen dosya biçimi (JPEG veya PNG kullanın)',
  'image_too_small': 'Görüntü çok küçük',
  'no_face_detected': 'Yüz bulunamadı',
  'multiple_faces': 'Birden fazla yüz var',
  'blurry': 'Fotoğraf bulanık',
  'too_dark': 'Ortam çok karanlık',
  'overexposed': 'Işık çok fazla',
  'face_too_small': 'Yüz kadrajda çok küçük',
  'regions_not_visible': 'Yüz bölgeleri görünmüyor',
  'eyes_not_visible': 'Gözler ve göz altı net görünmüyor (kameraya düz bakın)',
  'glasses': 'Gözlük göz çevresini kapatıyor (gözlüğü çıkarın)',
  'hair_covers_face': 'Saç alnı veya yüzü kapatıyor (saçı geriye alın)',
  'face_covered': 'Yüzün bir kısmı kapalı',
  'head_not_frontal': 'Yüz kameraya tam dönük değil',
  'head_tilted': 'Baş yana eğik (düz tutun)',
  'uneven_lighting': 'Işık yüzün bir tarafından geliyor (eşit ışık kullanın)',
  'image_out_of_scope': 'Görüntü analiz kapsamı dışında',
};
const triageTitles = {
  'proceed': 'Analiz tamamlandı',
  'limited': 'Sonuçlar sınırlı',
  'refer_dermatologist': 'Dermatoloğa danışmanızı öneririz',
  'retake': 'Lütfen yeni fotoğraf çekin',
};
const triageTexts = {
  'proceed': 'Bulgular önerilerde kullanılacak.',
  'limited': 'Bazı bulgular net değil; öneriler bu bulgular olmadan, profiline göre hazırlanacak.',
  'refer_dermatologist': 'Bu durum kozmetik bakım kapsamının dışında olabilir. Bir dermatoloğa danışmanız önerilir.',
  'retake': 'Fotoğraf analize uygun değil; boşuna analiz yapmamak için yeniden çekmen gerekiyor.',
};
const triageReasons = {
  'low_confidence_acne': 'Akne modeli bu fotoğrafta yeterince emin değil',
  'low_confidence_wrinkles': 'Kırışıklık modeli yeterince emin değil',
  'uncertain_under_eye': 'Göz altı sonucu kararsız bölgede',
  'severity_outside_cosmetic_scope': 'Akne seviyesi kozmetik bakım kapsamının dışında olabilir',
  'mock_backend': 'Deneme modelleri kullanıldı',
};
const exclusionReasons = {
  'product_not_verified': 'Ürün bilgisi doğrulanmamış',
  'not_available': 'Satışta değil',
  'over_budget': 'Bütçenizin üzerinde',
  'warning_conflicts_with_sensitivity': 'Üretici uyarısı hassasiyetinizle çelişiyor',
  'no_relevant_need': 'İhtiyaçlarınızla eşleşmiyor',
};

String label(Map<String, String> m, String? code) => code == null ? '—' : (m[code] ?? code);

String exclusionLabel(String r) {
  if (r.startsWith('contains_blocked_ingredient:')) {
    return 'Kaçındığınız içerik: ${r.split(':').last}';
  }
  return exclusionReasons[r] ?? r;
}
