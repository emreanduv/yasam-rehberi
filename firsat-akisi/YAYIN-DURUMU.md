# Fırsat Vitrini — Yayın durumu (2 Kasım 2026)

- Bundle ID / paket: `com.anduv.firsatakisi` · Sürüm 1.0.0 · yalnız iPhone (+ Android)
- Gizlilik: https://emreanduv.github.io/yasam-rehberi/firsat-akisi/gizlilik.html · Destek: …/firsat-akisi/
- Veri: `firsat-veri.yml` 3 saatte bir → `firsat-veri` dalı (`firsat.json`)

## Yapıldı
- [x] Uygulama (Market · Fırsatlar · Takip · Cüzdan · Bilgi), Fıstık simgesi ve açılış ekranı
- [x] Veri hattı: canlı tarama (yayınla aynı tarayıcı) + market katalogları + seçilmiş kampanyalar; GitHub'da deneme turu başarılı
- [x] Gizlilik ve destek sayfaları, mağaza metinleri
- [x] iOS (TestFlight) ve Android (imzasız AAB) iş akışları

## Sırada (Emre'nin onayıyla)
1. PR'ı birleştir (main) → veri hattı 3 saatte bir kendiliğinden çalışır
2. developer.apple.com → Identifiers → **com.anduv.firsatakisi** App ID kaydı · App Store Connect'te uygulama kaydı (ad: Fırsat Vitrini, SKU `firsatakisi`, Türkçe)
3. Actions → "Fırsat Vitrini · iOS" → Run workflow (1.0.0) → TestFlight "Dahili Test" grubu
4. Mağazaya sunma: Saat Vitrini gibi şimdilik bekletilebilir (aynı anda çok uygulama → spam uyarısı riski)

## 2 Kasım 2026
- App Store Connect kaydı: **Fırsat Vitrini** · uygulama no `6829551444` · bundle `com.anduv.firsatakisi` · SKU `firsatakisi`
- Kategoriler (Alışveriş / Yaşam Tarzı), alt başlık, gizlilik ve destek adresleri, açıklama, anahtar kelimeler, tanıtım metni, telif: API ile girildi
- iPhone 6.7" ekran görüntüleri (6 adet) yüklendi
- 1.0.0 (derleme 1) TestFlight'a yüklendi → "Mr. Anduv! Test" grubu (4 testçi) → beta incelemesine gönderildi
- Mağazaya gönderim: Saat Vitrini'deki gibi şimdilik beklemede (yalnız TestFlight)
- Google Play: Play Console'da uygulama kaydı henüz açılmadı (imzasız AAB builds-firsat-akisi dalında hazır)

## 4 Kasım 2026 · 1.0.1
- Test önerileri paketi: sekmelerde ipucu kartı, Bilgi > Nasıl kullanılır, Rehberi baştan göster, Puan ver (3. ve 10. kullanım gününde nazik soru), Arkadaşına öner, Bize yaz, Verilerimi sil (Yaşam Rehberi 1.0.1 ile aynı)
- Ortak dosya: tools/rehber-vitrin.js → www/js/rehber.js

## 27 Aralık 2026 · koyu tema ve İngilizce
- Bilgi › Genel: **Tema** Sistem / Aydınlık / Koyu (açılışta Sistem) ve **Dil** Türkçe / English; taslak + "Değişiklikleri kaydet", kaydetmeden çıkarken soru. İlk açılışta dil sorulur (`www/dil.js`, Yaşam Rehberi ile aynı dosya). Verilerimi sil ikisini de sıfırlar.
- Ortak dosya: tools/gorunum-vitrin.js → www/js/gorunum.js (Saat ve Fırsat'ta aynı); rehber.js de iki dilli.
- Canlı taramada birim fiyat ("/100 ml", "/ Adet") yeni fiyat sayılmaz, ürün adı kalmayan başlık alınmaz; "%10,2 ve Üzeri %20" → teklif "%10", başlık "%10, 2 ve Üzeri %20". Bir sonraki veri turunda geçerli olur; deneme `test/firsat_dogrula.py`.
- Türkçe kalanlar: kampanya başlığı, açıklaması, koşulları ve mağaza adları (kaynaktaki gibi), kalıba uymayan teklifler ("hediye Seti" gibi), lisans metni.
- Düzeltildi: Watsons "mağazadan hızlı teslim" kampanyası iki kez çıkıyordu; "%10 A", "%5 E" gibi yarım teklifler. Kullanılmayan `.kart .k-m` kuralının satır yüksekliği de Saat Vitrini ile eşitlendi (Ö, Ü, İ üstten kesilmesin). Teklif düzeltmesi canlı veride birleştirmeden sonraki ilk taramayla görünür.
- Mağaza sürümü alınmadı; mağaza metinleri ve görselleri değişmedi. Gerçek telefonda deneme: Yapılmadı.
