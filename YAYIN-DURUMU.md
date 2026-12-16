# Yaşam Rehberi — Yayın durumu (25 Ekim 2026)

- Bundle ID / paket: `com.anduv.yasamrehberi` · Sürüm 1.0.0
- Teknoloji: Capacitor 7 (iOS + Android), saf JS, internetsiz arama
- Veri: `www/data/core.json` + `index.json` — kuran-terminal'in mağaza veritabanından (`npm run veri`)
- Kaynaklar: QuranEnc (Rowwad 1.0.4, Ali Özek 1.0.0, Şaban Britiş 1.1.0, el-Muhtasar) + Tanzil Arapça metin
  QuranEnc şartı: değiştirme yok, kaynak+sürüm göster, güncel tut, uygunsuz reklam yok.

## Doğrulanan derlemeler (25 Ekim 2026)
- Android: iş akışı başarılı → imzasız `yasam-rehberi-1.0.0-1-unsigned.aab` `builds` dalında
- iOS: arşivleme başarılı; yükleme `ASC_KEY_P8` sırrı eklenmediği için durdu (beklenen)

## Yapılacaklar (sırayla)
1. [x] GitHub deposu: `emreanduv/yasam-rehberi` (public — Actions dakikaları ücretsiz)
2. [ ] App Store Connect'te uygulama kaydı, bundle ID `com.anduv.yasamrehberi` (son onay Emre)
3. [ ] Actions → "iOS (App Store Connect / TestFlight)" → TestFlight; ASC_KEY_P8 sırrı depoya eklenmeli
4. [ ] Play Console'da uygulama + kapalı test; Actions → "Android (Google Play paketi)" → `builds` dalındaki .aab imzalanır
       (yeni uygulama için yeni yükleme anahtarı: `imza-anahtari/yasam-rehberi-upload.jks`, git dışında, Drive'a yedekle)
5. [ ] Play kapalı testi: en az 12 kişi × 14 gün
6. [ ] Diyanet Mushafları İnceleme ve Kıraat Kurulu başvurusu (kuran-terminal/IZIN_TALEPLERI.md)
7. [ ] Gizlilik politikası sayfası (herkese açık bağlantı)
8. [ ] Herkese açık yayın: Diyanet onayından sonra

## Güncelleme çıkarma
1. QuranEnc'te yeni sürüm varsa: kuran-terminal'de `python build_db.py --magaza`, burada `npm run veri`, `npm test`
2. `www/` değişikliği → GitHub'a gönder → iOS ve Android iş akışlarını sürüm adını artırarak çalıştır

## Güncelleme — 25 Ekim 2026
- App Store Connect uygulama no: 6826874224 · TestFlight dahili + harici grup kuruldu, harici beta incelemesi gönderildi.
- Google Play uygulama no: 4973166921024096394 · Dahili test YAYINDA: sürüm 2 (1.0.0), minSdk 24.
- Dahili test bağlantısı: https://play.google.com/apps/internaltest/4700445078648883917
- Yükleme anahtarı: imza-anahtari/yasam-rehberi-upload.jks (kullanıcının Mac'inde; Drive'a yedeklenmeli).
- Sırada: gizlilik politikası sayfası, Play "Uygulama içeriği" formları, mağaza girişi, kapalı test için 12 testçi.

## Güncelleme — 25 Ekim 2026 (akşam)
- Gizlilik politikası yayında: https://emreanduv.github.io/yasam-rehberi/gizlilik.html (GitHub Pages, main/docs)
- Play: gizlilik, reklam yok, oturum açma yok, hedef kitle 13+, veri güvenliği (veri toplanmıyor), reklam kimliği yok, resmi kurum değil, finans yok, sağlık yok → kaydedildi. Kategori: Kitaplar ve Referans. Mağaza metinleri taslak kaydedildi.
- App Store: açıklama, anahtar kelimeler, destek URL'si, telif, sürüm 1.0.0, inceleme notu, alt başlık "Kur'an meallerini karşılaştır", kategori Referans/Kitaplar, yaş 4+, fiyat ücretsiz, gizlilik "Data Not Collected" → kaydedildi.
- Görseller: store/gorseller/ (play: 1080x1920 ×6, simge 512, öne çıkan grafik 1024x500; appstore: 1284x2778 ×6)
- Kullanıcıda bekleyen: Play iletişim e-postası, görsel yüklemeleri, IARC onay kutusu; Apple ekran görüntüleri, Content Rights, App Privacy "Publish", ülke uygunluğu (Diyanet kararına göre).

## Güncelleme — 25 Ekim 2026 (gece) · Mağaza kurulumu tamam
- Play: mağaza girişi (metin + simge + grafik + 6 ekran), iletişim bilgileri, tüm beyanlar, içerik derecelendirmesi (PEGI 3) → tamam. Üretim kilidi: kapalı test (12 testçi × 14 gün).
- App Store: 1.0.0 sayfası (metinler, iPhone 6 + iPad 6 ekran, build 2 bağlı), Content Rights, yaş 4+, ücretsiz, App Privacy yayınlandı. "Add for Review" BASILMADI — ülke uygunluğu Diyanet kararına bağlı.
- iOS hedefi 15.0'a çekildi (ITMS-90068); bir sonraki build'de gider.

## Güncelleme — 30 Ekim 2026 · ITMS-90683
- Build 4 uyarısı: `NSLocationAlwaysAndWhenInUseUsageDescription` eksikti (geolocation eklentisi bu API'ye dokunuyor). Info.plist'e eklendi; uygulama yine yalnızca "kullanırken" izni ister. Yeni build iOS iş akışından yüklendi.

## Park edilenler
- **Kıble bulma** (Kasım 2026): konum + pusula, cihaz içinde hesap, 2:144 kartı, pusulasız telefonda derece. Veri toplanmaz.
- **Android**: her düzeltmede imzalanmayacak; "en iyi sürüm" kararıyla tek paket → kapalı test (12 kişi × 14 gün). Play'de 2. dahili sürüm taslağı açık bekliyor.

## Güncelleme — 30 Ekim 2026 · Namaz sekmesi (build 5)
- Kıble sekmesi "Namaz" oldu: bugünün vakitleri, sıradaki vakte geri sayım, hicri tarih, Ramazan kartı (iftar/sahur geri sayımı), kıble pusulası.
- Yerel vakit bildirimleri: kendi "dıt-dıttt" sesimiz; vakit başına aç/kapat, 5–30 dk önce, Ramazan'da iftar/imsak + sahur (imsaktan 45 dk önce). iOS 64 sınırı → 60 bildirim (~12 gün), açılışta yenilenir.
- Doğruluk: Diyanet takvimi ile 7 il × 3 gün × 6 vakit = 126 karşılaştırma → 121'i 0–1 dk, 1 tanesi 2 dk.
- Android toplu sürümünde: SCHEDULE_EXACT_ALARM (kullanıcı izni) ve Play veri güvenliği beyanı kontrolü.

## Diyanet başvurusu — 30 Ekim 2026
- 17:52 Mushafları İnceleme ve Kıraat Kurulu'na (mushaflar@diyanet.gov.tr) usul sorusu e-postası gönderildi (form, dijital eserin teslim biçimi, DİYK meal görüşü).
- Başvuru paketi hazır (zip, depo dışında): Ek-1 internetsiz tek dosya HTML (tools/inceleme_surumu.py), Ek-2a Arapça+3 meal 1.610 sf, Ek-2b tefsir 753 sf (tools/tam_metin_pdf.py), Ek-3 kaynak/lisans, Ek-4 ekranlar (tools/ekler_pdf.py). Dilekçe: Claude Docs belgesi.
- 19:34 Din İşleri Yüksek Kurulu'na (dinisleriyk@diyanet.gov.tr, bilgi: mushaflar@) izin talebi gönderildi: DİYK fetvaları + Diyanet ilmihal metinlerinin uygulamada kaynak/bağlantıyla, değiştirilmeden, ücretsiz, internetsiz kullanımı (ileride "Hukuk" sekmesi için). Yanıt gelene kadar fetva metni uygulamaya konmaz; yalnızca fetva sayfası bağlantısı + ALO 190.
- Not: Gmail'de "ekliyorum/ekte" kelimeleri "ek unuttunuz mu" onayı açıyor; tarayıcı paneli bu onayı gizlediği için gönderim sessizce iptal oluyor. Bu kelimeler kullanılmaz.
- Dayanak: Kur'an-ı Kerim Basım ve Yayım Kriterleri Hakkında Yönetmelik (RG 02.11.2022/32001; md. 7–8, 8/3 DİYK görüşü, md. 11 yaptırım). Reddedilen metin değiştirilmez, TR sürümünden çıkarılır.

## Güncelleme — 30 Ekim 2026 · Miras sekmesi
- Alt menü: Ara · Sureler · Miras · Namaz · Kayıtlı; Ayarlar üst sağda ⚙️.
- Miras: sihirbaz (vefat eden, eş, çocuklar + vefat etmiş çocukların çocukları, anne-baba-büyükler, kardeşler, amca/yeğen, tutar) → iki tablo: feraiz (Hanefî) ve TMK md. 495–501; kesirle kesin hesap, TL tutarı, dayanak (ayet/madde), pay almayanlar ve nedenleri.
- Testler: test/miras.mjs (33 vaka: avl, redd, Ömeriyye, Himariyye, Minberiyye, maa'l-gayr, TMK zümreleri/halefiyet), test/miras_ekran.py. Bağımsız inceleme: feraiz sonuçlarının hepsi doğru; TMK'da amca/yeğen hatası düzeltildi.
- Diyanet dilekçesine "miras hesaplayıcı (feraiz) da içerir" satırı eklenecek (Kurul yanıtından sonra).

## Güncelleme — 31 Ekim 2026 · Tesbih, Saat ve Çarşı uygulamanın içinde
- Alt menü: Ara · Sureler · Miras · Namaz · Menü. Menü: Tesbih, Saat, Çarşı, Kayıtlı ayetler, Ayarlar. Namaz ekranında "Namaz sonrası tesbihat" kısayolu.
- Tesbih (ayrı sohbette yapılan artifact): sayaç, Esmâ, serbest zikir, tesbih atölyesi + tasarım kodu + usta kartı. Vakitler artık uygulamanın hesabından (Diyanet yöntemi); "namaz sonrası tesbihat" telefon bildirimi (3000+, en fazla 6). Ayet düğmeleri uygulamanın ayet ekranını açar.
- Saat (artifact adı "Vakit"): 20 kadran + kadran atölyesi, hatırlatıcılar, gelen kutusu, zamanlayıcı/kronometre/odak/uyku/dünya saati/güneşle kıble. Vakit ve konum uygulamadan; namaz hatırlatıcısı Namaz sekmesine yönlendirir; açık hatırlatıcılar + zamanlayıcı telefon bildirimi (2000+, en yakın 20). Örnek hatırlatıcılar kapalı başlar. Hatırlatıcı aç/kapa düğmesinin sıfır boyut hatası düzeltildi.
- Çarşı (Mac'teki commitlenmemiş kopyadan): 194 marka / 13 reyon (Wikidata CC0), barkod denetimi + kamerayla okutma (@capacitor/barcode-scanner 2.2.6). Kamera izni metni eklendi; Android minSdk 26 (eklenti şartı).
- Namaz bildirim üst sınırı 60 → 36 (toplam iOS 64 sınırı içinde).
- Yazı tipleri yerel (OFL): Cormorant Garamond, Bebas Neue, Share Tech Mono, VT323. Google Fonts bağlantısı yok; uygulama internetsiz.
- Testler: test/moduller.py (internetsiz açılış, vakit eşitliği, bildirim aralıkları, kalıcı depo, yönlendirmeler) + mevcut testler geçti.
- Android toplu sürümde kontrol: ML Kit barkod tarayıcısının Play "Veri güvenliği" beyanına etkisi; CAMERA izni.
- Mac'teki ~/yasam-rehberi kopyası eski (a608883) ve commitlenmemiş Çarşı değişiklikleri içeriyor; bunlar artık GitHub'da. Mac'te `git stash` ya da yeniden klonlama gerekecek.
- 31.10 sabah: alt menü Ara · Sureler · Namaz · Tesbih · Menü (kullanıcının isteği); Menü: Saat, Çarşı, Miras + Kayıtlı ayetler, Ayarlar. Namaz ekranındaki tesbihat kısayolu kaldırıldı (Tesbih artık sekme).
- 01.11: Çarşı taraması (Wikidata, merkezi Türkiye + Vikipedi sayfası olan 459 kayıt → listede olmayan 284'ten tüketiciye dönük 28'i eklendi; banka, holding, savunma, enerji, alkol/tütün bilerek dışarıda). File (BİM), Turkcell, Vodafone, KVK, Hepsiburada, BiTaksi, Cimri, kargolar, Kâmil Koç, Metro Turizm, Brisa, Türk Traktör, Oyak-Renault, lokantalar… Toplam 255 marka. Sahiplik düzeltmeleri carsi_veri.mjs FIX'te (Aras→Avusturya Postası, Kâmil Koç→FlixBus, Hepsiburada→Kaspi.kz, Viko→Panasonic…).
- Çarşı: bir marka birden fazla reyonda görünebilir (carsi.js EK_REYON: Teknosa ve Vatan Teknoloji'de de, KVK Market'te de).
- Wikidata'ya buluttan/Mac terminalinden erişim kapalıysa: `node tools/carsi_veri.mjs --sorgu` → query.wikidata.org'da çalıştır → `CARSI_JSON=sonuc.json npm run carsi`.
- NOT (öbür sohbetler): Çarşı'ya dokunmadan önce `git pull`; carsi.json 01.11 itibarıyla 255 kayıt.

## 1 Kasım 2026 · App Store'a gönderildi (1.0.0, yapı 26) — WAITING_FOR_REVIEW
- Kur'an içeriği Diyanet onayına kadar KAPALI: `www/js/ozellik.js` → `KURAN = false`. Kapalıyken Sor, Sureler, ayet ekranları,
  günün ayeti, miras ayet metinleri ve tesbihteki "Meallerde oku" yok; `tools/yayin_ayikla.mjs` veri dosyalarını pakete koymaz.
- Uygulamada: Bugün (vakit + sayaç, kıble, bildirimler), Tesbih, Saat, Çarşı, Miras + Apple Watch (bildirim, kıble, kadran parçası, GPS).
- Mağaza: alt başlık "Namaz vakti, kıble ve tesbih", kategori Yaşam Tarzı / Başvuru, yeni açıklama ve anahtar kelimeler,
  görseller `store/gorseller/v1-vakit/` (iş akışı "App Store görselleri" ile API'den yüklendi), inceleme notu güncel.
- Yayın ülkesi: yalnız Türkiye (saat uygulaması vakitleri Türkiye saatiyle hesaplıyor). Onaylanınca otomatik yayın.
- Diyanet onayı gelince: `KURAN = true` → mağaza metinlerini `store/magaza-metinleri.md` (eski bölüm) ile birleştir,
  görsellere meal ekranlarını ekle → 1.1.0 güncellemesi.

## 2 Kasım 2026 · Video incelemesi düzeltmeleri (yapı 27)
- iPhone'da sayfa yana kayıyordu: Saat'te küçük yazılı kutuya (15px) dokununca iOS ekranı yakınlaştırıp öyle bırakıyordu. index.html viewport `maximum-scale=1, user-scalable=no`; tüm giriş kutuları ≥16px (app.css, tesbih.html, saat.html); html/body overflow-x gizli.
- Tesbih: namaz tesbihatında sayı hedefi aşıyordu (Allâhu Ekber 231/34). Hedef dolunca dokunuş sıradaki zikre geçer, üçü bitince yeni tesbihat 1'den başlar; eski taşmış sayılar açılışta hedefe indirilir.
- Not: test/e2e.py, moduller.py, namaz.py, kible.py yeni "Bugün" düzenine göre güncellenmeli (eski seçicileri arıyor).
- 02.11 21:05: 1.0.0 Apple'dan Guideline 2.1 "Information Needed" ile döndü (ekran kaydı + notlar istendi). Kullanıcının kaydı kırpılıp (2:53, 26'daki hatalı anlar çıkarıldı) docs/inceleme/yasam-rehberi-app-review.mp4 olarak yayınlandı; inceleme notlarındaki [VIDEO_LINK] bu bağlantıyla dolduruldu; sürüme yapı 27 bağlandı. "Update Review" düğmesi kullanıcıda.
- 03.11 00:27: 1.0.0 (yapı 27) ONAYLANDI ve App Store'da yayında (READY_FOR_SALE, yalnız Türkiye): https://apps.apple.com/app/id6826874224

## 4 Kasım 2026 · Test önerileri paketi (1.0.1 · Yaşam Rehberi VR 1.0.2)
- Rehber (`www/js/rehber.js`): ekran ilk açılınca ipucu kartı ("Anladım" / "Rehberi kapat"); eski kullanıcıya (konum/kayıt/modül verisi olan) Bugün ipucu gösterilmez; durum Preferences'ta (`yr.rehber`).
- Nasıl kullanılır ekranı `#/rehber` (Bugün ekranındaki "? Nasıl kullanılır" ve Ayarlar'dan): bütün ipuçları, görülmeyenler altın çerçeveli, "Rehberi baştan göster", Arkadaşına öner, Bize yaz.
- Ayarlar'a eklendi: ★ Puan ver (yalnız iOS/Android), Arkadaşına öner, Görüş ve öneri → Bize yaz (mailto, konu "Yaşam Rehberi – Görüş ve öneri (sürüm, platform)"), Verilerimi sil (onaylı; Preferences.clear + yerel depo + bekleyen bildirimler; satın alma yok).
- Puan sorusu: 3. ve 10. farklı kullanım gününde Bugün ekranında ("Puan ver / Önerim var / Paylaş / Sonra"), en çok 2 kez, açık ipucu kartının üstüne binmez.
- Eklenti: `@capacitor-community/in-app-review@7.1.0` (Capacitor 7; 8.0.0 Capacitor 8 ister). Paylaşım zaten `@capacitor/share` ile. İş akışları `npm ci` + `cap sync` yapar.
- Gizlilik (docs/gizlilik.html): sahip, cihazda kalanlara rehber/puan sayacı, puan-paylaşım-e-posta-barındırma, silme talebi (uygulama içi + e-posta, 30 gün), İngilizce bölüm.
- Mağaza metni: açıklamanın ilk paragrafı aranan kelimelerle, Play kısa açıklaması, 1.0.1 sürüm notları (store/magaza-metinleri.md).
- Not: test/moduller.py `#/menu`'yü arıyor; menü 31.10'da kaldırıldığı için zaten güncellenmesi gerekiyordu (bu paketle ilgisi yok).
- Derleme: iOS ve Android iş akışları sürüm adı **1.0.1** (yapı/sürüm kodu iş akışı numarasından otomatik). Quest (VR): **1.0.2 / 3**.

## 7 Kasım 2026 · 1.1.0 — Kur'an içeriği açıldı, App Review'da
- Diyanet ön onayı geldi (Emre): `KURAN = true`. Sor, Sureler, ayet ekranları, günün ayeti, miras ayetleri, tesbihte "Meallerde oku", kıble kartında 2:144 geri geldi; alt menü Bugün · Sor · Sureler · Tesbih · Saat · Çarşı · Miras. 1.0.1'in rehber/Ayarlar paketi de bu sürümde (1.0.1 App Store'a hiç gönderilmedi).
- Testler: parity 44/44, miras 33/33; tarayıcıda Sor, arama, sureler, ayet, Bugün, Miras, Ayarlar, Rehber hatasız.
- iOS: yapı 29 (1.1.0) → sürüm sayfası `tools/asc_surum.py hazirla` (iş akışı "App Store sürümü"): metinler `store/surum/1.1.0.json`, alt başlık "Kur'an, namaz vakti ve kıble", içerik hakları USES_THIRD_PARTY_CONTENT, inceleme notu (QuranEnc/Tanzil lisansı, Diyanet ön onayı, video bağlantısı). Görseller `store/gorseller/v11/` (`node tools/magaza_gorsel.js` ile; iPhone 9, iPad 9, Watch 3).
- 7.11 09:3x (TR): **WAITING_FOR_REVIEW**. Onaylanınca otomatik yayın (yalnız Türkiye).
- Android: 1.1.0 imzasız .aab `builds` dalında → Emre dönünce Mac'te `bash imzala.sh` → Play kapalı test.
- Diyanet aksi bir karar verirse: `KURAN = false` → 1.1.1 (veri dosyaları paketten otomatik çıkar).

## 8 Kasım 2026 · 1.1.0 YAYINDA · 1.2.0 App Review'da (yapı 30, WAITING_FOR_REVIEW)
Ezan Vakti Pro'nun mağaza sayfasıyla özellik karşılaştırması sonrası (kod/tasarım kopyası yok; yalnız ortak işlevler):
- Kerahat uyarısı (Bugün; güneş doğuşu +45 dk, öğle −45 dk, akşam −45 dk) — `V.kerahatler`
- Kıble saati (güneş azimutu = kıble açısı; NOAA formülü; İstanbul 9.11 → 11:03) — `V.kibleSaati`, kıble kartında
- İmsakiye `#/imsakiye`: 30 gün, hicri gün, kıble saati sütunu; dinî günler (Diyanet takvimi Mayıs 2027'ye kadar `V.DINI_GUNLER`, sonrası hicri tahmin)
- Kaza takibi `#/kaza` (+, Kıldım −1, toplu gün ekle, sıfırla; `store` "kaza")
- Tesbih: "Özel" hedef (1–1.000.000)
- Metinler: `store/surum/1.2.0.json`. 1.1.0 onaylanınca: iOS/Android 1.2.0 derle → `asc-surum` hazirla (+ `node tools/magaza_gorsel.js` ile görseller) → gonder.
- Her yıl: `DINI_GUNLER` listesine Diyanet'in yeni yıl tarihlerini ekle.
- Sırada: telefon ana ekran/kilit ekranı widget'ları, ezan sesi seçimi, hatim takibi.

## 9 Kasım 2026 · 1.3.0 derlendi (TestFlight dahili; 1.2.0 incelemede)
- Hatim takibi `#/hatim` (Sureler'in üstünde kart): 30 cüz (Medine mushafı cüz başları, `CUZ`), okudum işareti, kaldığın yer (sure/ayet açınca otomatik), tamamlanan hatim sayısı; `#/sure/2?a=142` ayete atlar.
- iPhone widget'ı (iOS 17+): ana ekran küçük/orta, kilit ekranı dikdörtgen/yuvarlak/satır. Yeni hedef `YasamRehberiWidget` (com.anduv.yasamrehberi.widget), kod saat komplikasyonuyla ortak: `ios/App/WatchWidget/Komplikasyon.swift` (#if os(watchOS)/os(iOS)). Konum: telefonun konum izni (NSWidgetUsesLocation) ya da widget ayarında il; yoksa İstanbul.
- Android widget'ı (4×2, boyutlanabilir): `widget/VakitWidget.java` + `res/layout/widget_vakit.xml`; konum CapacitorStorage "settings".konum; vakit girince AlarmManager ile tazelenir; uygulamadan çıkınca da.
- Derlemeler: iOS 1.3.0 ✓ (imza otomatik, widget kimliği kaydedildi), Android 1.3.0 .aab ✓. 1.2.0 onaylanınca: `store/surum/1.3.0.json` + görseller (widget) → hazirla/gonder.
- Ezan sesi (9.11): Vakit bildirimleri › "Bildirim sesi": Kısa ses · Ezan (ilk 30 sn) · Telefonun sesi. Kayıt Wikimedia Commons "Beautiful adhan" (Adam-synagda, **CC0**; 3 CC0 aday ses analiziyle karşılaştırıldı: İstanbul kaydı sokak gürültülü, Adhan.ogg kısa/kısık). `ezan-sesi.yml` iş akışı aday listeler/indirir/30 sn'ye kırpar (loudnorm, sonu yumuşak). iOS `ios/App/App/ezan.caf` (IMA4), Android `res/raw/ezan.ogg`, ayrı bildirim kanalları (vakit / vakit-ezan / vakit-sistem). Ezan yalnız vakit girince; güneşte ve "x dk önce"de kısa ses. Künye: Ayarlar › Kaynaklar, `store/ses/ezan-kaynak.json`.
- 1.3.0 derlemeleri (iOS + Android) ✓; metinler `store/surum/1.3.0.json`. 1.2.0 onaylanınca: widget görselleri + hazirla/gonder.
- İlke: kaynaklar her zaman açık/özgür lisanslı (CC0/kamu malı öncelikli).

## 22 Kasım 2026 · 1.5.0 görsel yenileme (TestFlight'ta; Emre'nin cihazda bakışını bekliyor)
Emre: "çizimler, görseller yalapşap; çok daha iyisini yapabilirsin." Bütün ekranlar baştan çizildi (dış görsel yok, hepsi kod):
- **Bugün:** `www/js/sahne.js` canlı İstanbul ufku (gök/güneş/ay gerçek konuma göre NOAA, hilal hicri güne göre, kümülüs bulutlar, cami silüetleri, gece pencere ve şerefe ışıkları, Ramazan/kandil mahyası, Boğaz'da dalgalı yansıma, vapur, martılar), üstünde cam kart (sıradaki vakit); gün şeridi; vakit simgeleri; pirinç kıble pusulası (ibre ucunda mihrap ışığı, Kâbe çizilmez); çizimli kartlar (kandil, bayram, Ramazan feneri, seccade, tesbih halkası, ayet durağı, gün madalyonu).
- **Kur'an:** tezhipli sure başlığı (Arapça ad, besmele Fâtiha 1:1 verisinden), Arapça sure adları (Tanzil yazımı), ayet durakları, altın çerçeveli Arapça metin + ﴿ayet no﴾, hatim gülü (30 yaprak), rahle.
- **Tesbih:** ip, tane parıltısı ve gölgesi, çekilen tanelere altın kenar, altın halkalı merkez.
- **Sor/Çarşı/Miras:** bant çizimleri (`www/js/cizim.js`), 9 konu ve 13 reyon simgesi, akraba figürleri; bantlarda sekiz kollu yıldız örgüsü.
- **Yeni simge ve açılış ekranı:** `tools/ikon/ikon-uret.html` (sahne motoruyla); iOS, Watch, Android, bütün açılış boyutları.
- İngilizce sözlüğe yeni etiketler. Testler: parity 44/44, miras 33/33; Playwright'ta bütün ekranlar hatasız.
- Önizleme: https://emreanduv.github.io/yasam-rehberi/onizleme/ · Mağaza: `store/surum/1.5.0.json`, görseller `store/gorseller/v15`.
- Emre cihazda onaylayınca: `asc-surum` hazirla (`store/surum/1.5.0.json`, görseller `store/gorseller/v15`) → gonder; Android 1.5.0 .aab imzala → Play.

## 22 Kasım 2026 · 1.5.1 Saat: Vakit Serisi (TestFlight'a gidiyor)
- Ezan saatlerinin (Al Fajr gibi) ruhuyla, kendi çizimimiz dört kadran: Ana-Dijital Vakit (varsayılan), Vakit LCD, Kıble Pusulalı, Masa Ezan Saati. Logo/model kopyası yok; Kâbe çizilmez (kıble bezelde ışıklı mihrap kemeri).
- 1.5.0 incelemeye gönderilmedi; 1.5.1 onun yerine geçer: `store/surum/1.5.1.json`, görseller `store/gorseller/v15` (+ `10-saat`).
- Emre cihazda onaylayınca: `asc-surum` hazirla (1.5.1) → gonder; Android 1.5.1 .aab imzala → Play.
- 22 Kasım 23:07: Emre onayladı ("yapıştır"). 1.5.1 (derleme 40) metinler ve 10'ar görselle App Store incelemesine gönderildi: WAITING_FOR_REVIEW. Onay gelince `store/SON-SURUM` → 1.5.1.

## 24 Kasım 2026 · 1.6.0 Sofra (Denge, Yaşam Rehberi'ne katıldı) → TestFlight
- Emre: iki ayrı uygulama yerine tek uygulama; dinî ve Atatürk'le ilgili uygulamalar ücretsiz. Denge (emreanduv/denge) `www/moduller/sofra.html` olarak üçüncü modül oldu; Tam Sürüm kaldırıldı, Program Modu dahil her şey ücretsiz. Denge'nin kendi mağaza kaydı bekletilir, silinmez.
- Alt menüde Saat ile Çarşı arasında "Sofra"; Bugün'de günün kalori/su/adım özeti (`_sofra-ozet`); Ayarlar → "Açılışta: Bugün / Sofra".
- Dil Yaşam Rehberi'nden gelir; bildirimler ana pencerenin Capacitor köprüsüyle, yalnız Sofra kimlikleri (100000–299999) yenilenir, vakit bildirimlerine dokunulmaz.
- Kayıt `sofra.v1` (iCloud eşitlenir); öğün fotoğrafları `_sofra-foto.v1` (yalnız cihazda, 1 MB sınırı yüzünden).
- Düzeltme: "Kalan kcal" küsuratlı görünüyordu (1052.6999…), yuvarlandı.
- Gizlilik politikası Sofra kayıtlarıyla güncellendi (24 Kasım). Kamera izni metni Sofra'yı da anıyor.
- Mağaza: `store/surum/1.6.0.json`, görseller `store/gorseller/v16` (8-carsi yerine 8-sofra). 1.5.1 24 Kasım itibarıyla yayında (READY_FOR_SALE, SON-SURUM 1.5.1). 1.6.0 TestFlight'ta cihazda onaylanınca incelemeye gider.
- 24 Kasım (Emre: "to do listini tamamla öyle çıkarız mağazaya"): 1.6.0'a eklendi:
  - Oruç kartı: Ramazan (hicri 9. ay) kendiliğinden oruçlu gün; öğünler Sahur/İftar, iftara/sahur bitimine kalan süre, su planı; su hatırlatıcıları iftar+20 dk ile imsak−30 dk arasına kayar. Nafile günler (pazartesi-perşembe, eyyâm-ı bîz, Muharrem 9-11, Arefe, Şevval) bilgi olarak; "Oruçluyum / Niyetliyim". Bayram günleri oruç önerilmez. Hicri tarih ve vakitler YR köprüsünden (YR.hicri, YR.vakit).
  - Barkodla ekle: CapacitorBarcodeScanner (Çarşı'daki) + Open Food Facts API v2; bulunan ürünler `_sofra-barkod`'da önbellekte (internetsiz tekrar). Alerjen etiketleri profil alerjileriyle eşleşir. Gizlilik politikasına barkod sorgusu eklendi.
  - Sofra bildirim bütçesi 3 gün / en çok 24 (iOS 64 sınırı vakit bildirimleriyle paylaşılır).
- 24 Kasım 14:13: Emre TestFlight'ta onayladı ("Tamam"). 1.6.0 (derleme 42) App Store incelemesine gönderildi: WAITING_FOR_REVIEW. Onay gelince SON-SURUM → 1.6.0. Android 1.6.0 .aab imza bekliyor (imzala.sh).

## 27 Kasım 2026 · 1.6.1 kullanıcı görüşü → TestFlight
- Görüş 1: "ezan saatleri saatte 12.— olarak çıkıyor" (Ezan Vakti Pro'da da var). Apple Watch köşe (accessoryCorner) ve yuvarlak komplikasyonda "12:47" sığmayıp kesiliyordu. Köşe: ViewThatFits (12:47 → 12⁴⁷, küçülerek), yuvarlak: saat/dakika alt alta; dikdörtgen ve saat ana ekranında lineLimit + küçülme.
- Görüş 2: "Öğle ezanına 15 dk kaldı" uyarısı. Eskiden "X dk önce" vakit bildiriminin YERİNE geçiyordu; artık EK hatırlatma (Kapalı/5/10/15/20/30/45/60). Kimlikler g*20 (vakit 0–5, önceden 10–15, sahur 9). Saatte de "Ezandan önce" seçici (açıkken 5 gün × 10).
- 27 Kasım: 1.6.0 (Sofra) yayında, SON-SURUM 1.6.0. 1.6.1 TestFlight'a yüklendi (iOS + Watch derlendi), Android .aab hazır; Emre cihazda bakınca incelemeye.
- 27 Kasım 11:2x: Emre onayladı. 1.6.1 (derleme 43) App Store incelemesine gönderildi. Onay gelince SON-SURUM → 1.6.1.
- 27 Kasım 15:5x: Emre saatinden fotoğraf attı: Fotoğraflar kadranının alt satırında (accessoryInline) "AKŞAM 17…" kesiliyor. Düzeltme: ViewThatFits ("Akşam 17:45" → "Akş 17:45" → "17:45"). 1.6.1 incelemeden geri çekildi (asc-surum geri_cek), yeni derleme 1.6.1 ile yeniden gönderilecek.
- 27 Kasım: 1.6.1 derleme 44 (Watch tek satır düzeltmesiyle) yeniden incelemeye gönderildi.

## 10 Aralık 2026 · 1.6.2 "Vakte kalan süre" komplikasyonu → TestFlight
- 1.6.1 yayında (SON-SURUM 1.6.1). Oğuzhan (kullanıcı): "AKŞ 17:13 vaktin saati; benim istediğim saniye olmadan AKŞ 00:41 yazsın, seçenek olarak; ikisi aynı anda olursa mükemmel."
- İkinci widget türü `YasamRehberiKalan` (WidgetBundle): dakikada bir kayıt (2 saat, .atEnd), kalan süre yukarı yuvarlanır. Tek satırda ViewThatFits: "Akşam 17:13 · 00:41" → "Akş 17:13 · 00:41" → "Akşam 00:41" → "Akş 00:41" → "00:41". Eski "Sıradaki vakit" aynen duruyor; kadranda hangisi istenirse o seçilir.
- 10 Aralık 17:2x: Emre onayladı ("çıkalım mağazalara"). App Store: 1.6.2 (derleme 45) incelemeye gönderildi, WAITING_FOR_REVIEW; onay gelince SON-SURUM → 1.6.2.
- Google Play: android.yml artık AAB'yi Secrets'taki yükleme anahtarıyla (takma ad `yasamrehberi`) imzalıyor; `builds` dalında `-imzali.aab`. 1.6.2 (sürüm kodu 20) yerleşik tarayıcıdan (fetch + DataTransfer) **dahili test**e yüklendi ve yayınlandı. Play'de Yaşam Rehberi'nin yalnız dahili test kanalı var (uygulama adı "unreviewed"); herkese açılmak için kapalı test (12 testçi × 14 gün) ve mağaza girişi/uygulama içeriği formları sırada.
- 10 Aralık akşam · Play hazırlığı (Emre: "her oyun/uygulama App Store ve Google Play için hazır olsun; Testers Community kredisiyle bütün kapalı testleri aynı gün başlatacağım"):
  - Android yalnız yaklaşık konum: `ACCESS_FINE_LOCATION` manifestten kaldırıldı (tools:node="remove"), kible.js Android'de yalnız `coarseLocation` ister. Play "Konum izinleri" beyanı bu sayede gerekmez (Uygulama içeriği'nden düştü). Cihazda denenmeli (Android testçi).
  - Play mağaza girişi güncellendi: ad "Yaşam Rehberi: Namaz Vakti", kısa açıklama, tam açıklama (`store/play-giris.json`; Apple Watch ve widget satırları çıkarıldı). Ekran görüntüleri eski, Play oranında (≤2:1) yenileri sırada.
  - Kapalı test (Alpha): bütün ülkeler seçili; 1.6.2 (21) taslak sürüm hazır, sürüm notları TR+EN. Test kullanıcıları (Testers Community grubu) Emre kredi alınca eklenip incelemeye gönderilecek.
  - Dahili test: 1.6.2 (21) yayında.
  - Kalan tek beyan: Uygulama içeriği → tacirlik durumu (hesap "satıcı"; bu uygulama için "geçerli değil" önerilir, ücretsiz/kazançsız). Yasal beyan olduğu için Emre'nin onayıyla.

## 11 Aralık 2026 · 1.6.3 widget konumu (kullanıcı görüşü) → TestFlight
- 1.6.2 yayında (SON-SURUM 1.6.2). Oğuzhan: "kilit ekranı sayacı ve vakti güzel; tek sıkıntı konum, hep İstanbul; uygulamada vakitler konuma göre."
- Sebep: widget/komplikasyon yalnız `CLLocationManager().location` önbelleğine bakıyordu; widget sürecinde boş gelince İstanbul'a düşüyordu. Düzeltme: `TekKonum` (widget içinde tek seferlik requestLocation, 8 sn, il düzeyi doğruluk) + CLGeocoder ile şehir adı; son konum widget'ın kendi ayarında saklanır. AppDelegate her öne gelişte `WidgetCenter.reloadAllTimelines()`.
- 11 Aralık 12:1x: Emre onayladı. App Store: 1.6.3 (derleme 46) WAITING_FOR_REVIEW. Google Play: 1.6.3 (22) dahili testte yayında; kapalı test taslağı hâlâ 21, testler başlarken 22 ile değiştirilecek.
- 11 Aralık 14:1x: Emre onayladı; Play tacirlik beyanı kaydedildi (bu uygulama için satıcı değil). Kapalı test taslağı 22 (1.6.3) ile güncellendi. Play'de yayınlama özetinde bekleyen değişiklikler (mağaza girişi, ülkeler, tacirlik) kapalı test başlatılırken birlikte incelemeye gönderilecek; eksik yalnız Testers Community testçi grubu.

## 12 Aralık 2026 · 1.6.4 Günün öğüdü (Emre'nin fikri)
- 1.6.3 yayında (SON-SURUM 1.6.3). Emre: "angarya (içtiğin suyu işle) yerine doğru yönlendirme: su iç, ibadet saati, meditasyon zamanı, dengeli beslen; bugün sebze ağırlıklı ye desin ama sebebini de söylesin."
- `www/js/ogut.js`: 25 öğüt + 3 Ramazan öğüdü (başlık, öğüt, neden, kaynak; TR+EN). Sofra'nın dünkü kaydı varsa kişisel seçim (lif < 18 g → sebze; su < %60 → su; adım < %50 → yürüyüş, nedenin başına dünkü rakam). Bugün'de "Günün öğüdü" kartı ("Neden?" açılır), günlük bildirim (OGUT_BASE 4000, 3 gün ileri, saat Ayarlar'da, izin sormaz).
- Sofra: su bildirimleri "işle" demeden sebep söylüyor; Sofra'nın günlük motivasyon bildirimi kaldırıldı (öğüt onun yerine; günde iki dürtme olmasın).
- 12 Aralık 12:xx: Emre: "ayağa kalk, yürü, temiz hava al gibi bildirimler de olsun; tam bir sağlıklı yaşam rehberi, hem mental hem fiziksel." → **Gün içi molalar** 1.6.4'e eklendi (henüz incelemeye gitmemişti): 21 kısa hatırlatma (sabah esneme/ışık/günün tek işi; gün içi yürüyüş, temiz hava, göz 20-20-20, omuz, duruş, su, merdiven; ikindi nefes, kalk-esne, bildirimleri sustur, gün ışığı; akşam bir yakınını ara, ekranı bırak, üç güzel şey, akşam yürüyüşü, yarını hafiflet, sessiz beş dakika). Ayarlar → Gün içi molalar: Kapalı/Seyrek 2/Normal 4 (varsayılan)/Sık 6; namaz vaktine ±20 dk denk gelirse kayar; Ramazan gündüzü yeme-içme yok; en çok 8 bekleyen (MOLA_BASE 5000). iOS 64 sınırı için Sofra bildirim payı 24 → 14. Derlemeler: iOS run 48956615617 (TestFlight), Android 1.6.4 (24) imzalı AAB `builds` dalında. Emre'nin TestFlight onayı bekleniyor.
- 12 Aralık 12:2x: Emre onayladı. App Store: 1.6.4 (derleme 48) WAITING_FOR_REVIEW (inceleme notu 4000 karakter sınırı için eski sürüm geçmişi kısaltıldı). Google Play: 1.6.4 (24) dahili testte yayında; kapalı test taslağı 22 → 24 (TR/EN notlarla) kaydedildi, Testers Community grubu gelince incelemeye gidecek. App Store onayından sonra SON-SURUM 1.6.4 yapılacak.
- 12 Aralık 16:4x: **1.6.5 Ezan · ikinci okuyuş.** Emre ElevenLabs'te (metinden sese v4, kendi ses modeli) iki ezan okuyuşu üretti, ikincisini (43 sn) seçti ("daha akıcı"). İlk 29,0 sn cümle sonu sessizliğinde kesildi → ios/App/App/ezan2.caf, android raw/ezan2.ogg (araclar/ezan2-hazirla.sh, kaynak store/ses/ezan2-kaynak.json). Ayarlar → Bildirim sesi: "Ezan · ikinci okuyuş"; varsayılan yine CC0 müezzin kaydı; Kaynaklar'da yapay zekâ ses sentezi diye yazılı. iOS 1.6.5 TestFlight'ta; Android 1.6.5 (26) dahili testte yayında (ilk Android derlemesi Maven 429, yeniden). App Store: 1.6.4 WAITING_FOR_REVIEW olduğu için 1.6.5 onaydan sonra gönderilecek. Kapalı test taslağı hâlâ 24; Testers Community grubu gelince 26'ya çevrilecek.
- 12 Aralık 17:1x: **Hata:** 1.6.5'e "ikinci okuyuş" diye konan dosya ezan değil, Kaptan Mecit için üretilmiş maç spikeri kaydıydı (İndirilenler'deki ElevenLabs_…_v4 dosyaları). İçerik dinlenip doğrulanmadan konmuştu. 1.6.6: seçenek ve ses dosyaları kaldırıldı (kod yeri duruyor). 1.6.5 App Store'a gönderilmedi; Play dahili 1.6.6 ile değiştirilecek. Ders: bir ses dosyası, ne olduğu doğrulanmadan (konuşmayı yazıya dökerek ya da sahibine sorarak) ürüne girmez.
- 12 Aralık 18:4x: Emre: "0/8 su değil, 'bir bardak su iç, su içmek bünyeye çok iyi gelir' tarzı olsun, tüm bildirimler". Hatırlatıcılar modülü (saat.html): su ve göz molası aralıklı bildirimleri sayaç yerine dönen öğüt + sebep (ICERIK), ilaç ve yatma saati bildirimlerine de kısa sebep. 1.6.6 yeniden derlendi: iOS TestFlight (run 51), Play dahili 28. Kural: bildirim metni sayaç ya da 'uygulamaya gir, işle' değil; ne yapılacağı + kısaca neden.
- 13 Aralık 02:2x: 1.6.4 App Store'da yayında (SON-SURUM 1.6.4). 1.6.6 (derleme 51) hazırlanıp incelemeye gönderildi: WAITING_FOR_REVIEW. Google Play dahili 1.6.6 (28).
- 13 Aralık 18:3x: Emre'nin telefonunda hâlâ 'Su iç · Bugün 0/8 bardak.' çıktı. Sebep: Hatırlatıcılar planı (S.saatPlan) yalnız Hatırlatıcılar ekranı açılınca yeniden üretiliyor; eski metinli plan kayıtlı kalıp her açılışta yeniden kuruluyordu. 1.6.7: saatBildirimKur kayıtlı plandaki 'Bugün x/y bardak' gövdelerini öğüt + sebep metnine çevirir (suYeni). 1.6.6 incelemede olduğu için 1.6.7 App Store'a onaydan sonra gidecek.
- 13 Aralık 23:5x: 1.6.6 App Store'da yayında (SON-SURUM 1.6.6). 1.6.7 (derleme 52) incelemeye gönderildi: WAITING_FOR_REVIEW. Ezan ikinci okuyuş: ElevenLabs ses dönüştürme çıktısı Emre'ye göre ezan gibi değil; vazgeçildi. Yerine 'vakit anonsu' (Emre'nin sesiyle 'Öğle vakti girdi.') deneniyor, bir örnek üretildi, Emre'nin dinlemesi bekleniyor.
- 14 Aralık 01:1x: Emre 'Öğle vakti girdi.' anonsunu beğendi, diğer vakitleri istedi. 1.6.8 Vakit anonsu: ElevenLabs metinden sese (eleven_v4, Emre Anduv sesi, [calm]) İmsak/Güneş doğdu/Öğle/İkindi/Akşam/Yatsı; kayıtlar sayfa içinde opus'a alınıp aktarıldı (sha256 doğrulandı), loudnorm, iOS caf (anons_<vakit>.caf) + Android raw ogg; her vakte ayrı Android kanalı (vakit-anons-<vakit>). Ayarlar → Bildirim sesi → 'Vakit anonsu (sesli)'; önceden hatırlatmada kısa ses. Kaynaklar'da yapay zekâ ses sentezi diye yazılı.
- 14 Aralık 01:3x: 1.6.8 derlendi: iOS TestFlight (run 53), Play dahili 1.6.8 (30) yayında. App Store'a gönderim Emre'nin cihaz denemesinden sonra (1.6.7 hâlâ incelemede).

## Güncelleme — 14 Aralık 2026
- App Store: 1.6.7 onaylandı, yayında (READY_FOR_SALE); store/SON-SURUM = 1.6.7.
- 1.6.9 main'e birleşti (PR #5): Günlük yol + yılın ritmi (Diyanet 2027 dinî günler) + Pazartesi-Perşembe nafile oruç hatırlatması + bildirime dokununca ilgili sayfa. iOS (TestFlight) ve Android derlemeleri alındı; Play dahili testte 1.6.9 (31) yayında.
- App Store'a 1.6.9 gönderimi: TestFlight'ta cihazda denendikten sonra (1.6.8 vakit anonsu da onunla birlikte gider).
- Yol haritası: store/YOL-HARITASI.md
- 14 Aralık öğlen: PR #6 (millî günler, Cumartesi çarşı günü, oruçta hekim uyarısı, Cuma/teravih dili, s.a.v., fitre, kuvvet) main'e birleşti (Emre onayı). Yeni derlemeler: iOS TestFlight 1.6.9 (55 beklenir), Play dahili 1.6.9 (32) yayında. Günlük yol varsayılanı Dengeli (6) kalır (Emre).
- 14 Aralık 14:3x: Emre'nin onayıyla PR #4 (Gece Ufku görünümü, bayram/kandil şeridi, "Gece Ufku'nu bilgisayarına kur") ve PR #9 (saatte iftar/sahur sayacı, "İftar · Sahur" kadran parçası, Diyanet 2027 Ramazan tablosu) main'e birleşti. iOS 1.6.9 yeni derleme TestFlight'ta (dahili grup), Android 1.6.9 AAB derlendi. App Store gönderimi Emre'nin cihazda (telefon + saat) denemesinden sonra; 1.6.7 incelemedeyse ona dokunulmaz.
- 14 Aralık 17.10: PR #10 (denetim düzeltmeleri) ve PR #8 (ChatGPT denetimi: kaynaklı sağlık metinleri, iOS 64 bildirim bütçesi, 2027 Ramazan sınırları) main'e birleşti (Emre: "birleştir"). iOS TestFlight 1.6.9 yeni derleme, Play dahili 1.6.9 (34) yayında. App Store gönderimi Emre'nin cihaz denemesinden sonra.
- 14 Aralık akşam (Emre: "tastamam teslimat"): PR #10 (denetim düzeltmeleri: Miraç 4 Ocak 2027, saat vakitleri adhan-swift ile telefonla birebir, ortak modül 1.3.0) main'de. iOS 1.6.9 TestFlight dahili grupta; Google Play dahili test 1.6.9 (34) Kaydet ve yayınla ile yayında. App Store gönderimi Emre'nin telefon + saat denemesinden sonra.
- 14 Aralık 21.20: PR #11 (öğütlere 'neden' geri döndü) birleşti (Emre onayı). iOS TestFlight 1.6.9 (59), Play dahili 1.6.9 (36) yayında.
- 15 Aralık 22.55: Sesli meal (Emre'nin sesi, Nutuk ayarı): Fâtiha, Yâsîn, Amme cüzü 78–114 (39 sure, 20 MB). Akış: meal-ses-uret.yml + secrets.ELEVENLABS_API_KEY (kısıtlı anahtar, 60.000 kredi sınırı). iOS TestFlight 1.6.9 (60), Play dahili 1.6.9 (37).
- 15 Aralık 23.20: PR #13 (sesli meal Nutuk düzeninde: Bugün kartı, #/dinle, alttaki oynatıcı, iOS arka plan sesi) birleşti. iOS TestFlight 1.6.9 (61), Play dahili 1.6.9 (38).
- 16 Aralık 10.15: 1.6.9 (derleme 61) App Store incelemesine gönderildi (WAITING_FOR_REVIEW). Play: dahili 1.6.9 (38); üretim kanalı yok, kapalı test Testers Community bekliyor.
- 17 Aralık 02.15: 1.6.9 (derleme 61) App Store'da onaylandı, yayında (READY_FOR_SALE). store/SON-SURUM = 1.6.9.
