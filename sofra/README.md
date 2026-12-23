# Sofra

Telefonun sağlık verisinden form kartı. Şu an yalnız **veri okuma denemesi** vardır: son 7 günün ham değerleri gösterilir, Sağlık / Health Connect ile karşılaştırılır. Kart ve Yaşam Rehberi'ndeki Sofra modülü değerler tutunca eklenecek.

- `eklenti/`: salt okunur Capacitor eklentisi "Saglik". iPhone: HealthKit (Swift). Android: Health Connect (Kotlin). İkisi aynı biçimde ham kayıt verir.
- `www/js/saglik.js`: ortak hesap (tempolu dakika, uyku, yatış saati, kat, kuvvet). Bilinmeyen değer 0 değil `null`.
- `www/js/deneme.js`: deneme ekranı. Hiçbir değer kaydedilmez ya da gönderilmez.

## Kurallar
- Yazma izni istenmez; yalnız adım, tempolu dakika, kat, uyku ve antrenman okunur.
- Sağlık verisi iCloud'a yazılmaz (App Store 5.1.3): `esitle.js` eklenirse sağlık anahtarları `ESITLE_HARIC` olmalıdır.
- Adım temposu: dakikada 100 adım ve üstü. Tempolu dakika, egzersiz kaydı ile tempo ölçüsünün büyüğüdür.

## Çalıştırma
`npm ci`, `npm test`, `npm run serve` (tarayıcıda örnek veri), `npx cap sync`

## Mağazadan önce eksikler
Uygulama simgesi, standart özellikler (rehber, puan, paylaş, ses ve grafik ayarları, verilerimi sil), gizlilik sayfası, App ID'de HealthKit yetkisi, Play Health apps beyanı, iOS dışa aktarımında HealthKit yetkisi.
