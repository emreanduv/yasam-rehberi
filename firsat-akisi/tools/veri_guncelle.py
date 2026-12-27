#!/usr/bin/env python3
"""Fırsat Vitrini veri hattı — GitHub Actions'ta zamanlanmış çalışır (ücretsiz).

1) tools/secili.json   seçilmiş kampanyalar + marka dizini (node tools/secili.mjs üretir; kaynak/ = yayındaki dosyalar)
2) tools/akis/server.py  yayındaki canlı tarayıcının bir turu (mağaza ve banka kampanya sayfaları, robots.txt'ye uyar)
3) tools/katalog.py    market katalogları (zincir, katalog adı, tarih, bağlantı)
→ <hedef>/firsat.json  uygulamanın okuduğu sade biçim (varsayılan hedef: ./veri)

Bir kaynak o tur ulaşılamazsa önceki turun başlıkları korunur; bu tur çok az canlı başlık geldiyse
(siteler GitHub'ı engelledi vb.) önceki turun canlı başlıkları kullanılır, uygulama boşalmaz.

"dogru" alanı: kampanyanın mağazanın sayfasında en son görüldüğü an. Uygulama, bitiş tarihi yazmayan kampanyayı
son 7 gün içinde doğrulandıysa gösterir. Canlı başlıklar ve kataloglar bu turda okunduğu için doğrudur; elle seçilmişlerin
sayfası yeniden okunur (robots.txt'ye uyularak), başlığı ve oranı sayfada yazıyorsa ve sayfa "sona erdi" demiyorsa doğrulanmış
sayılır; o kampanya için bitti diyorsa listeden çıkar (kural: dogrula.py, test: test/firsat_dogrula.py). Sayfa bu tur okunamadıysa önceki doğrulama anı kalır; okunup bulunamadıysa silinir.
Kullanım: python3 tools/veri_guncelle.py [hedef_klasör]
"""
from __future__ import annotations

import gzip
import json
import re
import sys
import types
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, date
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ARAC = Path(__file__).resolve().parent
KOK = ARAC.parent
TR = ZoneInfo("Europe/Istanbul")
hedef = Path(sys.argv[1] if len(sys.argv) > 1 else "veri").resolve()
hedef.mkdir(parents=True, exist_ok=True)

# yayındaki sunucu saat vitrinini de içe aktarıyor; burada gerekmiyor → boş modül
sys.modules["saat_kaynak"] = types.ModuleType("saat_kaynak")
sys.path.insert(0, str(ARAC / "akis"))
sys.path.insert(0, str(ARAC))
import server as S  # noqa: E402
import katalog  # noqa: E402
from dogrula import bitti, sayfa_oku, trl, yaziyor  # noqa: E402

S.FIRST_SEEN_FILE = hedef / "first_seen.json"
try:
    S._first_seen.clear()
    S._first_seen.update(json.loads(S.FIRST_SEEN_FILE.read_text(encoding="utf-8")))
except Exception:
    pass

bugun = datetime.now(TR).date()
simdi = datetime.now(TR).isoformat(timespec="seconds")

# ── 1) seçilmiş kampanyalar ──
secili = json.loads((ARAC / "secili.json").read_text(encoding="utf-8"))


def sayfa(url):
    if not url.startswith("https://") or not S.robots_allows(url):
        return None
    try:
        with urlopen(Request(url, headers=S.HEADERS), timeout=12) as r:
            ham = r.read(3_000_000)
            if r.headers.get("Content-Encoding", "").lower() == "gzip":
                ham = gzip.decompress(ham)
            m = ham.decode(r.headers.get_content_charset() or "utf-8", "replace")
    except Exception:  # noqa: BLE001
        return None
    return sayfa_oku(m)


def secilmisleri_dogrula(liste, onceki_dogru, onceki_biten):
    """Sayfası "bitti" diyen kampanya (bitiş tarihi ileride olsa da) listeden çıkar; sayfa sonraki turda okunamazsa çıkmış kalır."""
    adresler = sorted({d["url"] for d in liste if d.get("url")})
    with ThreadPoolExecutor(max_workers=8) as havuz:
        sayfalar = dict(zip(adresler, havuz.map(sayfa, adresler)))
    kalan, biten, say = [], {}, 0
    for d in liste:
        m = sayfalar.get(d.get("url"))
        if bitti(d, m) if m else d.get("id") in onceki_biten:
            biten[d["id"]] = simdi if m else onceki_biten[d["id"]]
            continue
        kalan.append(d)
        if m and yaziyor(d, m):
            d["dogru"] = simdi
            say += not d.get("end")
        elif not m and d.get("id") in onceki_dogru:
            d["dogru"] = onceki_dogru[d["id"]]
    print(f"Seçilmişler: bitişi yazmayan {sum(1 for d in kalan if not d.get('end'))} kampanyadan {say} tanesi sayfasında doğrulandı "
          f"({sum(1 for m in sayfalar.values() if m)}/{len(adresler)} sayfa okundu)", flush=True)
    for d in liste:
        if d.get("id") in biten:
            print(f"  bitmiş, çıkarıldı: {d.get('store')} · {d['title']} (yazan bitiş: {d.get('end') or 'yok'})", flush=True)
    return kalan, biten


# ── 2) canlı tarama ──
onceki_yol = hedef / "firsat.json"
if not onceki_yol.exists():
    onceki_yol = KOK / "www" / "data" / "firsat.json"
try:
    onceki = json.loads(onceki_yol.read_text(encoding="utf-8"))
except Exception:
    onceki = {}
onceki_dogru = {x["id"]: x["dogru"] for x in onceki.get("items", []) if x.get("id") and x.get("dogru")}
secili["deals"], biten = secilmisleri_dogrula(secili["deals"], onceki_dogru, onceki.get("biten") or {})
print("Canlı tarama…", flush=True)
S.refresh()
canli = [d for d in S._cache.get("deals", []) if d.get("title") and str(d.get("url", "")).startswith("https://")]
for d in canli:
    if not d.get("cached"):      # cached: kaynak bu turda yanıt vermedi, eski başlık taşındı
        d["dogru"] = simdi
    elif d.get("id") in onceki_dogru:
        d["dogru"] = onceki_dogru[d["id"]]
kaynaklar = list(S._cache.get("sources", []))
print(f"  {len(canli)} canlı başlık · {sum(1 for s in kaynaklar if s.get('ok'))}/{len(kaynaklar)} kaynak", flush=True)

# ── 3) market katalogları ──
print("Market katalogları…", flush=True)
try:
    kataloglar, kdurum = katalog.tara(S.HEADERS, S.robots_allows, bugun, log=lambda m: print(m, flush=True))
except Exception as e:  # noqa: BLE001
    kataloglar, kdurum = [], {"name": "Market katalogları", "ok": False, "items": 0, "error": str(e)[:160]}
for d in kataloglar:
    d["dogru"] = simdi
kaynaklar.append(kdurum)
print(f"  {len(kataloglar)} katalog · {kdurum.get('error', 'tamam')}", flush=True)

# güvenlik: bu tur canlı başlık çok azsa önceki turunkiler kullanılır
onceki_canli = [x for x in onceki.get("items", []) if x.get("live")]
if onceki_canli and len(canli) < len(onceki_canli) * 0.4:
    print(f"::warning::Bu tur {len(canli)} canlı başlık geldi (önceki {len(onceki_canli)}); önceki turunkiler korunuyor")
    canli = None
onceki_kat = [x for x in onceki.get("items", []) if x.get("katalog") and (not x.get("end") or x["end"] >= bugun.isoformat())]
if not kataloglar and onceki_kat:
    kataloglar = None

# ── yerli / yabancı (yayındaki app.js ile aynı kural) ──
def kelime(adlar):
    adlar = sorted({trl(a) for a in adlar if a}, key=len, reverse=True)
    return re.compile(r"(?:^|[^\w])(" + "|".join(re.escape(a) for a in adlar) + r")(?=$|[^\w])") if adlar else None


MARKALAR = [dict(m, re=kelime([m["n"], *m.get("a", [])])) for m in secili["markalar"] if not m.get("off")]
KART_BANKA = {"Maximum": "Türkiye İş Bankası", "World": "Yapı Kredi", "Axess": "Akbank", "Bankkart": "Ziraat Bankası", "Paraf": "Halkbank", "VakıfBank": "VakıfBank"}
YABANCI = kelime(["MediaMarkt", "Watsons", "Shell", "Amazon", "IKEA", "Tchibo", "Decathlon", "Nike", "adidas", "Sephora", "Rossmann", "Domino's", "Domino’s",
                  "Miniso", "Pandora", "Steam", "GeForce NOW", "Epic Games", "Dockers", "Converse", "Levi’s", "Levi's", "New Balance", "PUMA", "Columbia",
                  "Lacoste", "Vans", "Hummel", "Metro", "TEDi"])


def yerli(d):
    magaza, baslik = trl(d.get("store")), trl(d.get("title"))
    kart = {KART_BANKA.get(c) for c in d.get("cards") or []}
    return any(m["re"] and (m["n"] in kart or m["re"].search(magaza) or (m.get("t") and m["re"].search(baslik))) for m in MARKALAR)


BOLUM = {"Market": "market", "Kişisel Bakım": "bakim", "Yemek": "yemek", "Ev & Yaşam": "ev", "Beyaz Eşya": "ev", "Giyim": "giyim", "Spor": "giyim",
         "Takı & Aksesuar": "giyim", "Taraftar": "giyim", "Teknoloji": "teknoloji", "Oyun": "teknoloji", "Pazaryeri": "teknoloji", "Banka": "kart",
         "Seyahat": "gezi", "Oto & Mobilite": "gezi", "Akaryakıt": "gezi", "Eğlence": "eglence", "Hobi & Oyuncak": "cocuk", "Çocuk": "cocuk",
         "Anne & Bebek": "cocuk", "Evcil Hayvan": "ev"}
GENEL = re.compile(r"FIRSAT\s*·\s*KOŞULLARI AÇ", re.I)
ALAN = ("id", "store", "title", "headline", "offer", "detail", "category", "start", "end", "endGuess", "cards", "channels", "how", "conditions",
        "url", "source", "emoji", "oldPrice", "newPrice", "katalog", "dogru")


TEMA = re.compile(r"\b(?:yerli|Yerli|YERLİ)(?:\s+ve\s+(?:milli|Milli))?\s+(?=\w)")


def temasiz(metin):
    """Uygulama metinlerinde tema sözcükleri yazmaz (Emre'nin kuralı): 'Yerli dijital platform tabii' → 'Dijital platform tabii'."""
    y = TEMA.sub("", metin)
    return y[:1].upper() + y[1:] if y and metin[:1].isupper() else y


def sade(d, tur):
    x = {k: d[k] for k in ALAN if d.get(k) not in (None, "", [])}
    if tur != "canli":
        for k in ("title", "headline", "detail"):
            if isinstance(x.get(k), str):
                x[k] = temasiz(x[k])
    if GENEL.search(x.get("offer", "")):
        x["offer"] = "Kampanya"
    x["store"] = re.sub(r"\s+Ekim kataloğu$", "", x.get("store", ""), flags=re.I)
    x["bolum"] = BOLUM.get(d.get("category"), "diger")
    x["t"] = d.get("firstSeen") or d.get("added") or (d.get("start") and d["start"] + "T00:00:00+03:00") or ((d.get("checked") or "2026-01-01") + "T00:00:00+03:00")
    if yerli(d):
        x["yerli"] = 1
    elif YABANCI.search(trl(d.get("store"))):
        x["yabanci"] = 1
    if tur == "canli":
        x["live"] = 1
        x.pop("detail", None)        # canlı başlıkların açıklaması kalıp metin; uygulama kendisi yazar
    return x


items, gorulen, basliklar, kimlikler = [], set(), set(), set()


def ekle(liste, tur):
    for d in liste:
        if d.get("end") and d["end"] < bugun.isoformat():
            continue
        baslik = str(d.get("title", "")).casefold()
        anahtar = (baslik, d.get("url", ""))
        if d.get("id") and d["id"] in kimlikler:   # aynı kampanya iki kaynak dosyasında: ilki kalır
            continue
        if anahtar in gorulen or (tur in ("canli", "onceki") and baslik in basliklar):
            continue
        gorulen.add(anahtar)
        if d.get("id"):
            kimlikler.add(d["id"])
        basliklar.add(baslik)
        items.append(d if tur == "onceki" else sade(d, tur))


ekle(secili["deals"], "secili")
if kataloglar is None:
    ekle(onceki_kat, "onceki")
else:
    ekle(kataloglar, "katalog")
if canli is None:
    ekle(onceki_canli, "onceki")
else:
    ekle(canli, "canli")

cikti = {
    "checkedAt": simdi,
    "kaynak": {"ok": sum(1 for s in kaynaklar if s.get("ok")), "toplam": len(kaynaklar),
               "yanit_yok": sorted({s["name"] for s in kaynaklar if not s.get("ok")})[:40]},
    "biten": biten,
    "items": items,
}
(hedef / "firsat.json").write_text(json.dumps(cikti, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
say = {}
for x in items:
    say[x["bolum"]] = say.get(x["bolum"], 0) + 1
print(f"firsat.json: {len(items)} kampanya · {sum(1 for x in items if x.get('live'))} canlı · {sum(1 for x in items if x.get('katalog'))} katalog · "
      f"{sum(1 for x in items if x.get('yerli'))} 🇹🇷 · {say} · {simdi}")
gunluk = {}
for x in items:
    if x["bolum"] in ("market", "bakim", "yemek"):
        gunluk[x["store"]] = gunluk.get(x["store"], 0) + 1
print("günlük ihtiyaç mağazaları:", dict(sorted(gunluk.items(), key=lambda kv: -kv[1])))
print("yanıt vermeyen:", ", ".join(cikti["kaynak"]["yanit_yok"]))

