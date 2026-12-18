# Yaşam Rehberi: yol haritası (18 Aralık 2026)

Emre'nin hedefi (14 Aralık 2026): Yaşam Rehberi, öğütleri, bildirimleri, önerileri ve hatırlatmalarıyla insanı iyi bir Müslüman ve sağlıklı, huzurlu, kendiyle ve çevresiyle barışık biri yapmaya yardım etsin. Spor, ibadet, beslenme, sükûnet ve günlük düzen hiç uğraştırmadan gelsin: **bildirimleri takip edip uygulamak yeterli olsun.**

İlkeler: uydurma ayet/hadis yok (ayet yalnız uygulamadaki meal verisinden, kaynağıyla); dinî günler Diyanet takvimine göre; tıbbi tavsiye değil genel bilgi; veri cihazda kalır; bildirim "gir, işle" demez, ne yapılacağını ve kısaca nedenini söyler.

## Tamamlananlar

| Sürüm | İş | Durum |
|---|---|---|
| 1.6.4 | Günün öğüdü (öğüt + sebep, kaynaklı), gün içi molalar | App Store'da yayında (1.6.6 ile) |
| 1.6.6–1.6.7 | Su ve mola bildirimleri sayaç değil öğüt + sebep | 1.6.6 yayında, 1.6.7 incelemede |
| 1.6.8 | Vakit anonsu (her vakte sesli anons, Emre'nin ses modeli) | TestFlight + Play dahili |
| 1.6.9 | **Günlük yol**: gün namaz vakitlerine yaslanır. Sabah niyet ve hafif hareket, kuşlukta günün ayeti, öğleden sonra yürüyüş ve dengeli tabak, ikindide zikir ve nefes, akşam aile ve şükür, yatsıdan sonra muhasebe ve uyku. Sade 4 / Dengeli 6 / Tam 8; Cuma hazırlığı; Ramazan'da gündüz yeme-içme yok | App Store'da yayında |
| 1.6.9 | **Yılın ritmi**: kandil geceleri, ilk teravih, bayram arifeleri ve bayram sabahı, Aşure, hicri yılbaşı, üç aylar (Diyanet 2027 takvimi) | main'de |
| 1.6.9 | **Haftanın ritmi**: Pazar ve Çarşamba akşamı isteğe bağlı nafile oruç (sahur) hatırlatması; Ramazan'da ve bayram günlerinde gelmez; Ayarlar'dan kapatılır | main'de |
| 1.6.9 | **Millî günler**: 12 Mart, 18 Mart, 23 Nisan, 19 Mayıs (spora bağlı), 15 Temmuz, 30 Ağustos, 29 Ekim, 10 Kasım (09.00, saygı duruşundan önce) | main'de |
| 1.6.9 | **Cumartesi çarşı günü**: ölçülü alışveriş, emeği tanı (Çarşı'da künye), mahalle esnafı, kul hakkı; dokununca Çarşı | main'de |
| 1.6.9 | Hassasiyet düzeltmeleri: oruçta hekim uyarısı, Cuma/teravih herkese uygun dil, (s.a.v.), fitre zamanı, kuvvet hareketi (DSÖ) | main'de |
| 1.6.9 | Bildirime dokununca ilgili sayfa (günün ayeti → o ayet, diğerleri → Bugün) | main'de |
| 1.6.10 | Kendi müziğinle kullan: başka uygulamanın sesi durmaz; sesli meal çalarken öncelik onda (G140) | 1.7.0 ile |
| 1.7.0 | **Cuma hutbesi**: Cuma 10.00'da o haftanın hutbesinin başlığı + girişinden kısa, değiştirilmemiş alıntı (kaynak: Diyanet İşleri Başkanlığı); tam metin ve ses resmî sitede. Bayram hutbeleri de. Veri haftalık bulut görevinden (Perş/Cuma 07.43 ve 16.43), uygulama `www/hutbe/son.json`'u GitHub'dan okur | 1.7.1 (bayrak 2893 cetveli ile) App Store incelemesinde (64), 18 Ara; Play alpha'da 1.7.0 (40) incelemede, onaydan sonra 1.7.1 |
| — | Diyanet'e izin dilekçesi (tam metin + sesin uygulama içinde gösterimi): `store/diyanet-izin-dilekcesi.md`, CİMER'den Emre gönderir. İzin gelirse hutbe ekranı tam metni ve sesi içerde gösterir | ⏳ Emre |

## Sıradakiler

1. **Sabah namazına kalkış**: imsaktan önce isteğe bağlı nazik uyandırma; akşam "erken yat" ile bağlı.
2. **Haftalık hareket hedefi**: Sofra'daki adım verisi varsa günlük yolun yürüyüş durakları ona göre (az yürünen gün biraz daha).
3. **Kur'an okuma ritmi**: hatim takibine bağlı "bugün iki sayfa" hatırlatması, kaldığın yerden açılır.
4. **Haftalık muhasebe**: Cuma akşamı kısa bir haftalık özet (kaç gün yürüdün, su, uyku), yargılamadan.
5. **Diyanet 2028 takvimi** yayımlanınca `www/js/ogut.js` → `DINI` tablosuna eklenir (Kasım 2027'ye kadar).
6. **Kapalı test**: Testers Community grubu gelince Play kapalı testi en güncel sürüme.

## Kaynaklar
- Dinî günler 2027: Diyanet İşleri Başkanlığı takvimi (basında yayımlanan liste; milligazete.com.tr ve gazetebirlik.com'da karşılaştırıldı, 14 Aralık 2026).
- Beslenme öğütleri: DSÖ, Türkiye Beslenme Rehberi (TÜBER).
