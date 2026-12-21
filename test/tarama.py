"""Tam tarama (21 Aralık 2026): bütün sayfalar TR/EN, dik ve yan telefon ölçüsünde; sayfa hatası, konsol hatası, taşma,
boş sayfa ve widget verisi (localStorage widget) denetlenir. Kullanım: python3 -m http.server 8765 -d www &  python3 test/tarama.py <klasör>"""
import sys, json, re, time
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]
ROTALAR = ["", "sor", "ara?q=sabır", "ayet/2/255", "sureler", "sure/36", "sure/1", "dinle", "hatim", "kaydedilenler", "kaza",
           "namaz", "imsakiye", "kible", "tesbih", "saat", "sofra", "carsi", "carsi/liste", "miras", "rehber", "hutbe",
           "menu", "ayarlar", "ozet"]
rapor = {}
TR_KALIP = re.compile(r"\b(ve|için|ile|bir|gün|vakit|Konum|Ayarlar|kapalı|açık|Bugün|sıradaki|kaldı)\b")
with sync_playwright() as p:
    b = p.chromium.launch()
    for dil in ("tr", "en"):
        for w, h in ((390, 844), (844, 390)):
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=True, has_touch=True,
                                locale="tr-TR", geolocation={"latitude": 41.02, "longitude": 29.01}, permissions=["geolocation"])
            ctx.add_init_script(f"""localStorage.setItem('mranduv.dil','{dil}');
              if(!localStorage.getItem('settings')) localStorage.setItem('settings', JSON.stringify({{konum:{{lat:41.02,lon:29.01,t:Date.now()}}}}));
              localStorage.setItem('yr:rehber', JSON.stringify({{bitti:true}}));""")
            pg = ctx.new_page()
            hatalar = []
            pg.on("pageerror", lambda e: hatalar.append("pageerror: " + str(e)[:300]))
            pg.on("console", lambda m: m.type == "error" and hatalar.append("console: " + m.text[:300]))
            pg.goto("http://localhost:8765/index.html"); pg.wait_for_timeout(2500)
            for r in ROTALAR:
                onceki = len(hatalar)
                pg.goto(f"http://localhost:8765/index.html#/{r}"); pg.wait_for_timeout(700)
                txt = pg.inner_text("body")
                tasma = pg.evaluate("() => document.documentElement.scrollWidth > innerWidth + 2")
                anahtar = f"{dil}-{w}x{h}-#{r}"
                kayit = {"hata": hatalar[onceki:], "tasma": tasma, "uzunluk": len(txt)}
                if dil == "en":
                    kayit["tr_kalinti"] = sorted(set(TR_KALIP.findall(txt)))[:12]
                if len(txt) < 40: kayit["bos"] = True
                rapor[anahtar] = kayit
                if w == 390: pg.screenshot(path=f"{OUT}/{dil}-{r.replace('/','_').replace('?','_') or 'ana'}.png")
            wv = pg.evaluate("() => localStorage.getItem('widget')")
            rapor[f"{dil}-{w}x{h}-widget"] = {"widget_kaydi": (json.loads(wv) if wv else None) and {k: (v if k != 'v' else len(v)) for k, v in json.loads(wv).items()}}
            ctx.close()
    b.close()
json.dump(rapor, open(f"{OUT}/rapor.json", "w"), ensure_ascii=False, indent=1)
sorun = {k: v for k, v in rapor.items() if v.get("hata") or v.get("tasma") or v.get("bos") or v.get("tr_kalinti")}
print(json.dumps(sorun, ensure_ascii=False, indent=1)[:6000])
print("widget:", {k: v for k, v in rapor.items() if k.endswith("widget")})
