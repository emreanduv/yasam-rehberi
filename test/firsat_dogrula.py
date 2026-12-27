#!/usr/bin/env python3
"""Fırsat Vitrini: kampanya sayfası "bitti" mi diyor? (python3 test/firsat_dogrula.py; ağ gerekmez)"""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "firsat-akisi" / "tools"))
from dogrula import bitti, sayfa_oku, yaziyor  # noqa: E402

BITMIS = ["Kampanya sona erdi.", "Bu kampanya sona ermiştir.", "Süresi doldu", "Kampanyanın süresi dolmuştur.", "SÜRESİ GEÇMİŞ", "Kampanya bitti!", "Kampanya katılım: kampanya bitti", "Stoklar bitti", "Kampanyamız 30 Kasım'da bitmiştir.",
          "Kampanya sonlandırılmıştır.", "İlan yayından kaldırıldı.", "Bu kampanya artık geçerli değildir.", "Bu teklif artık geçerli değil", "Kampanya tamamlanmıştır.", "Kampanyamız başarıyla tamamlandı.",
          "Teklif geçerliliğini yitirmiştir.", "Kampanya sona erdi. Kuponlar hesabında kalır.", "Süresi doldu. Kartınıza yüklenen puanlar kullanılabilir.", "Kampanya bitti. Ürünlerimizi inceleyin.",
          "<span>Süresi doldu</span><div>Kartlar</div>", "Bu kampanya geçerli değildir.", "Kampanya artık aktif değildir.", "Kampanyamız kapanmıştır.", "Başvurular kapandı.", "Kampanya sona erdirilmiştir.", "Kampanya durdurulmuştur.",
          "Kampanyaya katılım tarihi geçmiştir.", "Kampanya kontenjanı dolmuştur.", "Kampanya sona er<b>di</b>.", "Kampanya sona er<wbr>miştir.", "Kampanya sona er&shy;di.", "<div>Kampanyanın süresi</div><div>doldu</div>"]
SUREN = ["Kampanya bittikten sonra puanlar yüklenir.", "Kampanya sona erdiğinde kalan haklar silinir.", "Süresi dolduktan sonra kupon kullanılamaz.", "Kampanya 31 Aralık'ta sona erecektir.",
         "Stoklar bitmeden al.", "Parazit, Oyun Bitti, Muhteşem Yedili", "Stoklar bittiğinde kampanya sona ermiş sayılır.", "Kampanya bitti mi?", "Süresi geçmiş kuponlar kullanılamaz.", "Süresi dolmuş kartlar katılamaz.", "Kampanya bitiminde",
         "Siparişiniz tamamlandı.", "Kampanya diğer indirimlerle birlikte geçerli değildir.", "Stoklar tükenirse kampanya sona ermiş olacaktır.", "Süresi dolan puanlar silinir.", "Banka kampanyayı durdurma hakkını saklı tutar.", "Kontenjan dolduğunda kampanya biter.", "Bu kart şubelerde geçerli değildir.", "Kampanya süresince geçerlidir."]
hata = 0


def bak(ad, sonuc, beklenen):
    global hata
    if sonuc != beklenen:
        hata += 1
        print("✘", ad, "→", sonuc)


for c in BITMIS + SUREN:
    bak(c, bitti({"title": "Yazlık gömleklerde fırsat"}, sayfa_oku(f"<p>{c}</p>")), c in BITMIS)

D = {"title": "Kahvelerde ikinci bardak hediye", "offer": "%50 indirim"}
dolgu = "<p>" + "Kampanya koşulları mağazada yazar. " * 20 + "</p>"
kart = lambda ad, not_="": f"<div><h3>{ad}</h3><p>%50 indirim</p><span>{not_}</span></div>"  # noqa: E731
kendi = lambda govde: sayfa_oku(f"<title>Kahvelerde ikinci bardak hediye | Mağaza</title><h1>Kahvelerde ikinci bardak hediye</h1><p>%50 indirim</p>{govde}")  # noqa: E731
liste = lambda *k: sayfa_oku("<title>Kampanyalar</title><h1>Kampanyalar</h1>" + dolgu.join(k))  # noqa: E731
BIZIM, BASKA = "Kahvelerde ikinci bardak hediye", "Spor ayakkabıda sepette fırsat"
for ad, s, b in [
    ("kendi sayfası, sürüyor", kendi(dolgu), False),
    ("kendi sayfası, altta bitti yazıyor", kendi(dolgu * 3 + "<p>Bu kampanya sona ermiştir.</p>"), True),
    ("kendi sayfası, başka kampanya bitmiş", kendi(dolgu + "<h2>Diğer kampanyalar</h2>" + kart(BASKA, "Süresi doldu")), False),
    ("menüde geçmiş kampanyalar, altta bitti yazıyor", sayfa_oku("<title>Kahvelerde ikinci bardak hediye</title><nav>Kahvelerde ikinci bardak hediye " + dolgu + "<a>Geçmiş kampanyalar</a><a>Diğer kampanyalar</a></nav><h1>Kahvelerde ikinci bardak hediye</h1><p>%50 indirim</p>" + dolgu + "<p>Kampanya sona erdi.</p>"), True),
    ("h1 yok, menüden sonra bitti yazıyor", sayfa_oku("<title>Kahvelerde ikinci bardak hediye</title><a>Diğer kampanyalar</a>" + dolgu + "<p>%50 indirim. Kampanya sona erdi.</p>"), True),
    ("kendi sayfası, diğer kampanyalarla birleştirilemez cümlesinden sonra bitti", kendi(dolgu + "<p>Diğer kampanyalarla birleştirilemez. Bu kampanya sona ermiştir.</p>"), True),
    ("kendi sayfası, diğer kampanyalarımız başlığı altında başkası bitmiş", kendi(dolgu + "<h2>Diğer kampanyalarımız</h2>" + kart(BASKA, "Süresi doldu")), False),
    ("liste, bizimki bitmiş", liste(kart(BASKA), kart(BIZIM, "Süresi doldu")), True),
    ("liste, uzaktaki başka kampanya bitmiş", liste(kart(BIZIM), kart(BASKA, "Süresi doldu")), False),
    ("başlık bir arada geçmiyor, sayfa bitti diyor", sayfa_oku("<h1>Duyuru</h1><p>Kahveler</p>" + dolgu + "<p>ikinci bardak</p>" + dolgu + "<p>hediye. Kampanya sona erdi.</p>"), True),
]:
    bak(ad + " (bitti)", bitti(D, s), b)
    if ad[:4] in ("kend", "list"):
        bak(ad + " (yazıyor)", yaziyor(D, s), not b)
bak("oran sayfada yok", yaziyor({**D, "offer": "%70 indirim"}, kendi(dolgu)), False)
bak("başlık sayfada yok", yaziyor({**D, "title": "Tatil otellerinde erken rezervasyon"}, kendi(dolgu)), False)
bak("betik içindeki yazı sayılmaz", bitti(D, kendi("<script>var m='Kampanya sona erdi';</script>")), False)

# teklif kısaltması: sonraki sözcüğün ilk harfi teklife karışmaz (server.py içindeki iki tanım okunur; betiğin kendisi çalıştırılmaz)
kod = (Path(__file__).resolve().parent.parent / "firsat-akisi" / "tools" / "akis" / "server.py").read_text(encoding="utf-8")
alan = {"re": re}
exec(re.search(r"^PERCENT = .*$", kod, re.M).group(0), alan)
exec(re.search(r"^def nice_offer.*?(?=^\S)", kod, re.M | re.S).group(0), alan)
TEKLIF = {"3 Al %10 Az Öde": "%10", "Turlarda %5 Ek İndirim Fırsatı": "%5 Ek indirim", "akaryakıtta %3 avantajlı!": "%3", "%50'ye varan indirim": "%50'ye varan indirim",
          "%40’a Varan İndirim": "%40’a varan indirim", "%50 ye varan indirim": "%50 ye varan indirim", "%20 İndirim": "%20 indirim", "%8'e varan taksit": "%8'e varan", "Sepette %25!": "%25", "%15 Yaz indirimi": "%15",
          "Tek Ürün %10,2 ve Üzeri %20 İndirim": "%10", "%12,5 indirim": "%12,5 indirim", "%2,15 faiz": "%2,15"}
for c, beklenen in TEKLIF.items():
    bak("teklif: " + c + " → " + alan["nice_offer"](alan["PERCENT"].search(c).group(0)), alan["nice_offer"](alan["PERCENT"].search(c).group(0)) == beklenen, True)
# fiyat ikilisi: birim fiyat (100 ml, adet) yeni fiyat sayılmaz; geriye ürün adı kalmayan başlık alınmaz
exec(re.search(r"^PRICE = .*?(?=^def stable_id)", kod, re.M | re.S).group(0), alan)
IKILI = {"Deodorant 150 ml 179,00 TL ( 119,33 TL /100 ml)": None, "179 , 00 TL ( 119,33 TL /100 ml) 179,00 TL": None, "Maden Suyu 200 ml 6'lı 66,00 TL 10,50 TL Koliyle Alımda / Adet": None,
         "Maden Suyu 6'lı 66,00 TL 10,50 TL / Adet": None, "%33 179,00 TL 119,33 TL": None, "Pamuklu gömlek 349,00 TL 139,00 TL": (349.0, 139.0, "Pamuklu gömlek"), "Duş jeli 500 ml 200,00 TL 150,00 TL (30,00 TL/100 ml)": (200.0, 150.0, "Duş jeli 500 ml"),
         "Deodorant ₺179,00 ₺139,00 (₺92,67/100 ml)": (179.0, 139.0, "Deodorant")}
for c, beklenen in IKILI.items():
    s = alan["price_pair"](c)
    bak("fiyat: " + c, s and (s["old"], s["new"], s["title"]), beklenen)
print("SONUÇ", f"KALDI ({hata})" if hata else f"GEÇTİ ({len(BITMIS) + len(SUREN) + 20 + len(TEKLIF) + len(IKILI)} deneme)")
sys.exit(bool(hata))
