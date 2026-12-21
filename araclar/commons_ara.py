"""Wikimedia Commons'ta lisansı uygun gerçek fotoğraf adayları (G153 gerçek görsel kuralı).
Yalnız CC0, kamu malı ve CC BY (SA/NC/ND yok); en az 2000 px. Adayların 1200 px küçük kopyası ve bilgileri aday/ klasörüne yazılır.
Kullanım: python3 araclar/commons_ara.py aday "sorgu 1" "sorgu 2" ..."""
import json, os, re, sys, time, urllib.parse, urllib.request
UA = {"User-Agent": "YasamRehberiGorselTarama/1.0 (github.com/emreanduv/yasam-rehberi)"}
API = "https://commons.wikimedia.org/w/api.php?"
IZIN = re.compile(r"^(CC0|Public domain|PD|CC BY \d|CC BY-\d|Attribution)", re.I)
YASAK = re.compile(r"SA|NC|ND", re.I)
def al(u):
    for i in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: print("tekrar", e); time.sleep(10 * (i + 1))
    raise SystemExit("ulaşılamadı")
cik = sys.argv[1]; os.makedirs(cik, exist_ok=True); liste = []
for q in [x for x in sys.argv[2:] if x.strip() and not x.startswith("#")]:
    # Yalnız yapılandırılmış veride lisansı CC0 / CC BY 2.0-3.0-4.0 / kamu malı görünen dosyalar
    lis = "haswbstatement:P275=Q6938433|P275=Q19125117|P275=Q14947546|P275=Q20007257|P6216=Q19652"
    d = {}
    for i in range(5):
        d = json.loads(al(API + urllib.parse.urlencode({"action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap " + lis, "gsrnamespace": 6,
        "gsrlimit": 40, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiextmetadatafilter": "LicenseShortName|Artist|LicenseUrl",
        "iiurlwidth": 1200, "format": "json", "maxlag": 5})))
        if "error" not in d: break
        print("hata", d["error"].get("code")); time.sleep(20 * (i + 1))
    pg = d.get("query", {}).get("pages", {}); print(q, "->", len(pg), "sonuç", list(d.keys()))
    for p in pg.values():
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", ""); print("  ", ii["width"], lic, p["title"][5:60])
        if not IZIN.match(lic) or YASAK.search(lic.replace("CC BY", "")) or ii["width"] < 1800: continue
        if any(x["baslik"] == p["title"] for x in liste): continue
        ad = f"{len(liste):03d}.jpg"
        try: open(os.path.join(cik, ad), "wb").write(al(ii["thumburl"]))
        except SystemExit: continue
        liste.append({"dosya": ad, "sorgu": q, "baslik": p["title"], "lisans": lic, "lisansUrl": m.get("LicenseUrl", {}).get("value", ""),
                      "yazar": re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip(), "en": ii["width"], "boy": ii["height"],
                      "asil": ii["url"], "sayfa": ii["descriptionurl"]})
        time.sleep(1)
    time.sleep(8)
json.dump(liste, open(os.path.join(cik, "adaylar.json"), "w"), ensure_ascii=False, indent=1)
print(len(liste), "aday")
