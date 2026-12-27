# Saat Vitrini — Yayın durumu (1 Kasım 2026)

- Bundle ID / paket: `com.anduv.saatvitrini` · Sürüm 1.0.0 · yalnız iPhone (+ Android)
- App Store Connect uygulama no: **6829435134** · SKU `saatvitrini` · birincil dil Türkçe
- Gizlilik: https://emreanduv.github.io/yasam-rehberi/saat-vitrini/gizlilik.html · Destek: …/saat-vitrini/
- Veri: `saat-veri.yml` 6 saatte bir → `saat-veri` dalı (`vitrin.json`)

## Yapıldı
- [x] App ID kaydı (developer.apple.com) ve App Store Connect uygulama kaydı
- [x] Uygulama bilgileri: alt başlık "Saat vitrini ve fiyat takibi", kategori Alışveriş / Yaşam Tarzı, yaş 4+ (anket: hepsi hayır)
- [x] Fiyat: ücretsiz · Ülke: yalnız Türkiye
- [x] Gizlilik politikası adresi; veri toplama: "Data Not Collected" (yayınlanmayı bekliyor)
- [x] Sürüm 1.0.0 metinleri: tanıtım, açıklama, anahtar kelimeler, destek URL, telif, inceleme notu
- [x] iPhone 6.7" ekran görüntüleri (6 adet, `store/saat-vitrini/gorseller/iphone67`) API ile yüklendi
- [x] iOS derlemesi 1.0.0 (2) App Store Connect'e yüklendi · TestFlight "Dahili Test" grubu (Emre, otomatik dağıtım)
- [x] Android imzasız AAB → `builds-saat-vitrini` dalı

## Karar (1 Kasım 2026, Emre)
- Şimdilik **mağazalara sunulmuyor** (aynı anda çok uygulama → spam uyarısı riski). Yalnız TestFlight'ta deneniyor; Play'de uygulama da oluşturulmadı.
- TestFlight: 1.0.0 (2) "Dahili Test" grubunda, kurulmaya hazır.

## Sunma zamanı gelince (Emre'nin onayı)
1. App Store Connect → App Privacy → **Publish**
2. App Information → **Content Rights** (üçüncü taraf içerik: satıcıların herkese açık ürün bilgileri; fotoğrafları kullanılmıyor)
3. Sürüm sayfası → App Review iletişim bilgileri (ad, telefon, e-posta) → derleme seç → **Add for Review / Submit**
4. Play Console → yeni uygulama formu hazır: iki beyan kutusu → **Uygulama oluştur**
5. Play: AAB'yi Mac'teki yükleme anahtarıyla imzala (Yaşam Rehberi'ndeki `imzala.sh` yolu), dahili teste yükle

## 4 Kasım 2026 · 1.0.1
- Test önerileri paketi: sekmelerde ipucu kartı, Bilgi > Nasıl kullanılır, Rehberi baştan göster, Puan ver (3. ve 10. kullanım gününde nazik soru), Arkadaşına öner, Bize yaz, Verilerimi sil (Yaşam Rehberi 1.0.1 ile aynı)
- Ortak dosya: tools/rehber-vitrin.js → www/js/rehber.js

## 27 Aralık 2026 · mağaza görselleri
- iPhone (6), Google Play (6) ve öne çıkan görsel yeniden çekildi: satıcı fotoğrafı, gerçek marka ve satıcı adı yok; ürünler kendi 3B modellerimiz (`tools/urun_modelleri.py` → `tools/urun_webp.py` → `tools/magaza_saat.py`). Kaynak kaydı: `store/GORSEL-LISANSLARI.md`.
- **Mağazaya yüklenmedi.** App Store Connect'te eski kareler duruyor; değişmeleri Emre'nin onayıyla.
- Karelerdeki ürün görselleri artık uygulamanın içinde de aynı (App Store 2.3.3): aşağıdaki "uygulamada ürün görselleri" bölümü.

## 27 Aralık 2026 · koyu tema ve İngilizce
- Bilgi › Genel: **Tema** Sistem / Aydınlık / Koyu (açılışta Sistem) ve **Dil** Türkçe / English; taslak + "Değişiklikleri kaydet", kaydetmeden çıkarken soru. İlk açılışta dil sorulur (`www/dil.js`, Yaşam Rehberi ile aynı dosya). Verilerimi sil ikisini de sıfırlar.
- Ortak dosya: tools/gorunum-vitrin.js → www/js/gorunum.js (Saat ve Fırsat'ta aynı); rehber.js de iki dilli.
- Köşe yazılarının İngilizcesi `www/data/kose.json` içinde her kaydın `en` alanında (ad, alt, metin); Türkçesinin çevirisi, yeni bilgi yok. `en` yoksa Türkçesi görünür.
- Türkçe kalanlar: ürün, marka ve satıcı adları, lisans metni.
- Mağaza sürümü alınmadı; mağaza metinleri ve görselleri değişmedi. Gerçek telefonda deneme: Yapılmadı.

## 27 Aralık 2026 · uygulamada ürün görselleri
- Kart, saatin fırsatı, ayrıntı ve takip satırında düz simge yerine kendi 3B modellerimiz (21 görsel, `www/urunler`). Seçim ürünün adına ve özelliklerine göre (`app.js` `gorsel()`); kordonu yazmayan kol saatinde sade üç modelden biri. Modeli olmayan ürün (doğal taş ya da silikon bileklik, kulüp ürünü) ve açılmayan dosyada simge görünür. Deneme: `test/saat_cins.mjs`.
- `tools/magaza_saat.py` artık çekimde görsel değiştirmiyor; kareler uygulamanın kendi ekranı. **Mağazaya yüklenmedi.**
