"""Seçilmiş kampanya mağazanın sayfasında duruyor mu, sayfa o kampanyanın bittiğini mi söylüyor? (ağ yok; test: python3 test/firsat_dogrula.py)"""
from __future__ import annotations

import html
import re
import unicodedata


def trl(s):
    return str(s or "").replace("I", "ı").replace("İ", "i").lower()


def duz(metin):
    """Karşılaştırma için: küçük harf, işaretsiz, yalnız harf ve rakam."""
    m = unicodedata.normalize("NFD", trl(metin)).replace("ı", "i")
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in m if not unicodedata.combining(c))))


def sayfa_oku(ham):
    """HTML → {"metin": düz metin, "baslik": sayfanın adı ve h1 başlıkları}"""
    m = re.sub(r"<(script|style|noscript)\b.*?</\1>|<!--.*?-->", " ", ham, flags=re.S | re.I)
    yaz = lambda x: f" {duz(html.unescape(re.sub(r'<[^>]+>', ' ', x)))} "  # noqa: E731
    return {"metin": yaz(m), "baslik": yaz(" ".join(re.findall(r"<(?:title|h1)\b[^>]*>(.*?)</(?:title|h1)>", m, flags=re.S | re.I)))}


# Yalnız bitmiş diyen cümle: "sona erdi", "süresi dolmuştur", "artık geçerli değildir". Sözcük sonu aranır; "sona erdiğinde", "bittikten sonra",
# "süresi dolduktan sonra", "sona erecektir" süren kampanyanın koşuludur. "Bitti" tek başına yetmez (film adı olabilir).
# Ardından gelen söz de koşula çevirebilir ("sona ermiş sayılır", "bitti mi").
BITTI = re.compile(
    r" (?:sona er(?:di|mis|mistir)|(?:kampanya|firsat|indirim|teklif|stok|sure|basvuru|katilim)\w*(?: \w+){0,3} (?:bitti|bitmistir)|sonlan(?:di|mis|mistir)|sonlandiril(?:di|mis|mistir)|suresi (?:gecti|gecmis|gecmistir|doldu|dolmus|dolmustur)"
    r"|yayindan kaldiril(?:di|mis|mistir)|artik gecerli degil(?:dir)?|gecerliligini (?:yitirdi|yitirmistir|kaybetti|kaybetmistir)"
    r"|kampanya(?:miz|si|mizin suresi)?(?: \w+){0,3} tamamlan(?:di|mistir))"
    r"(?= )(?! (?:mi|ise|gibi|say\w*|kabul|ol(?:sa|ur|acak|mas|dug)\w*|kupon\w*|kod\w*|urun\w*|kart\w*|puan\w*|cek\w*) )")
BASKA = re.compile(r" (?:(?:diger|benzer|ilgili|onerilen|populer|biten|gecmis|sona eren) (?:kampanya|firsat)lar\w*|ilgini(?:zi)? cekebilir) ")


def _sozler(d):
    # sözcük kökten aranır ("kahvelerde" → "kahveler…"); kısa sözcük tam
    return {" " + w[:max(4, len(w) - 3)] for w in duz(d["title"]).split() if len(w) >= 4 and not w.isdigit()}


def _geciyor(sozler, metin):
    return bool(sozler) and sum(w in metin for w in sozler) >= 0.75 * len(sozler)


def kendi_metni(d, s):
    """Sayfanın bu kampanyayı anlatan bölümü; ayrılamazsa bütün sayfa (yanılırsa kampanyayı gizler, bitmişi göstermez)."""
    metin, sozler = s["metin"], _sozler(d)
    if _geciyor(sozler, s["baslik"]):      # sayfa yalnız bu kampanyanın: alttaki "diğer kampanyalar" bölümü hariç
        ilk = min(i for i in (metin.find(w) for w in sozler) if i >= 0)
        b = next((x for x in BASKA.finditer(metin) if x.start() > ilk + 200), None)
        return metin[:b.start() + 1] if b else metin
    pay = 2 * len(duz(d["title"])) + 40      # liste sayfası: başlığın geçtiği yerlerin çevresi
    yerler = [m.start() for w in sozler for m in re.finditer(re.escape(w), metin)]
    yerler = [y for y in yerler if _geciyor(sozler, metin[y:y + pay])]
    return " | ".join(" " + metin[max(0, y - 60):y + pay + 200] + " " for y in yerler) if yerler else metin


def bitti(d, s):
    return bool(BITTI.search(kendi_metni(d, s)))


def yaziyor(d, s):
    """Başlıktaki anlamlı sözcüklerin en az dörtte üçü ve teklifteki bütün sayılar sayfada geçiyor, sayfa bittiğini söylemiyor mu?"""
    sayilar = set(re.findall(r"\d+", duz(f"{d['title']} {d.get('offer', '')}")))
    return _geciyor(_sozler(d), s["metin"]) and all(f" {n} " in s["metin"] for n in sayilar) and not bitti(d, s)
