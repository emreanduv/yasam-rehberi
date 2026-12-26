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


SINIR = re.compile(r"[.!?;…](?=\s|$)|\x1e")
BLOK = r"</?(?:p|div|li|ul|ol|h[1-6]|t[dhr]|table|section|article|header|footer|nav|main|aside|button|br|hr|dl|dt|dd|label|option|title)\b[^>]*>"


def _yaz(parca):
    """HTML parçası → düz metin; cümle ve kutu sınırı " . " olarak kalır ("süresi doldu. Kartınıza…" ile "süresi dolmuş kart" ayrılsın)."""
    m = re.sub(r"</?(?:b|i|em|strong|u|mark|font|sub|sup|wbr)\b[^>]*>", "", parca, flags=re.I)      # sözcüğün ortasında olabilir: "er<b>di</b>"
    m = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(BLOK, "\x1e", m, flags=re.I)))
    m = re.sub("[\u00ad\u200b-\u200d\u2060\ufeff]", "", m)
    return " " + " . ".join(x for x in map(duz, SINIR.split(m)) if x) + " "


def sayfa_oku(ham):
    """HTML → {"metin": düz metin, "baslik": sayfanın adı ve h1 başlıkları, "h1": [(başlık, metinde bittiği yer)]}"""
    m = re.sub(r"<(script|style|noscript)\b.*?</\1>|<!--.*?-->", " ", ham, flags=re.S | re.I)
    h1 = [(_yaz(x[1]), len(_yaz(m[:x.end()])) - 1) for x in re.finditer(r"<h1\b[^>]*>(.*?)</h1>", m, flags=re.S | re.I)]
    return {"metin": _yaz(m), "baslik": _yaz(" ".join(re.findall(r"<title\b[^>]*>(.*?)</title>", m, flags=re.S | re.I))) + " ".join(x for x, _ in h1), "h1": h1}


# Yalnız bitmiş diyen cümle: "sona erdi", "süresi dolmuştur", "artık geçerli değildir". Sözcük sonu aranır; "sona erdiğinde", "bittikten sonra",
# "süresi dolduktan sonra", "sona erecektir" süren kampanyanın koşuludur. "Bitti" tek başına yetmez (film adı olabilir).
# Ardından gelen söz de koşula çevirebilir ("sona ermiş sayılır", "bitti mi").
BITTI = re.compile(
    r" (?:sona er(?:di|mis|mistir)|(?:kampanya|firsat|indirim|teklif|stok|sure|basvuru|katilim)\w*(?: \w+){0,3} (?:bitti|bitmistir)|sonlan(?:di|mis|mistir)|sonlandiril(?:di|mis|mistir)|sona erdiril(?:di|mis|mistir)|durdurul(?:du|mus|mustur)|suresi (?:gecti|gecmis|gecmistir|doldu|dolmus|dolmustur)"
    r"|yayindan kaldiril(?:di|mis|mistir)|artik (?:gecerli|aktif) degil(?:dir)?|(?:kampanya|teklif|firsat|indirim)\w*(?: su an(?:da)?| halen| bugun)? (?:gecerli|aktif) degil(?:dir)?"
    r"|(?:kampanya|basvuru|katilim|teklif|firsat|kayit)\w*(?: \w+){0,3} kapa(?:ndi|nmis|nmistir|tildi|tilmis|tilmistir)|tarihi (?:gecti|gecmistir)|kontenjan\w* (?:doldu|dolmus|dolmustur)|gecerliligini (?:yitirdi|yitirmistir|kaybetti|kaybetmistir)"
    r"|kampanya(?:miz|si|mizin suresi)?(?: \w+){0,3} tamamlan(?:di|mistir))"
    r"(?= )(?! (?:mi|ise|gibi|say\w*|kabul|ol(?:sa|ur|acak|mas|dug)\w*|kupon\w*|kod\w*|urun\w*|kart\w*|puan\w*|cek\w*) )")
BASKA = re.compile(r"(?<= \. )(?:(?:diger|benzer|ilgili|onerilen|populer|biten|gecmis|sona eren) (?:kampanya|firsat)lar(?:imiz)?|ilgini(?:zi)? cekebilir)(?= \. )")      # yalnız tek başına duran başlık; "Diğer kampanyalarla birleştirilemez" kesmez


def _sozler(d):
    # sözcük kökten aranır ("kahvelerde" → "kahveler…"); kısa sözcük tam
    return {" " + w[:max(4, len(w) - 3)] for w in duz(d["title"]).split() if len(w) >= 4 and not w.isdigit()}


def _geciyor(sozler, metin):
    return bool(sozler) and sum(w in metin for w in sozler) >= 0.75 * len(sozler)


def kendi_metni(d, s):
    """Sayfanın bu kampanyayı anlatan bölümü; ayrılamazsa bütün sayfa (yanılırsa kampanyayı gizler, bitmişi göstermez)."""
    metin, sozler = s["metin"], _sozler(d)
    if _geciyor(sozler, s["baslik"]):      # sayfa yalnız bu kampanyanın: alttaki "diğer kampanyalar" bölümü hariç
        son = next((yer for ad, yer in s["h1"] if _geciyor(sozler, ad)), None)      # başlıktan önceki "Geçmiş kampanyalar" menüdür, metni kesmez
        b = BASKA.search(metin, son) if son else None
        return metin[:b.start() + 1] if b else metin
    pay = 2 * len(duz(d["title"])) + 40      # liste sayfası: başlığın geçtiği yerlerin çevresi
    yerler = [m.start() for w in sozler for m in re.finditer(re.escape(w), metin)]
    yerler = [y for y in yerler if _geciyor(sozler, metin[y:y + pay])]
    return " | ".join(" " + metin[max(0, y - 60):y + pay + 200] + " " for y in yerler) if yerler else metin


def bitti(d, s):
    m = kendi_metni(d, s)
    return bool(BITTI.search(m) or BITTI.search(m.replace(" . ", " ")))      # söz iki kutuya bölünmüş de olabilir


def yaziyor(d, s):
    """Başlıktaki anlamlı sözcüklerin en az dörtte üçü ve teklifteki bütün sayılar sayfada geçiyor, sayfa bittiğini söylemiyor mu?"""
    sayilar = set(re.findall(r"\d+", duz(f"{d['title']} {d.get('offer', '')}")))
    return _geciyor(_sozler(d), s["metin"]) and all(f" {n} " in s["metin"] for n in sayilar) and not bitti(d, s)
