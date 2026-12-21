"""Okunurluk denetimi (Emre'nin kuralı, 21 Aralık 2026: "beyaz arka plana beyaz yazı fontundan vazgeç, genel kural").
Her sayfada görünen her yazının rengi, gerçekte üstünde durduğu zeminle WCAG kontrast oranına göre ölçülür:
normal yazı en az 4,5, büyük/kalın yazı en az 3. Aydınlık ve koyu (Gece) temada, dik telefon ölçüsünde.
Zemin resim ya da gradyan ise o öğe atlanır (fotoğraf üstündeki yazı örtü katmanıyla ayrıca gözle denetlenir).
Kullanım: python3 -m http.server 8765 -d www &  python3 test/kontrast.py   (kalan sorun varsa çıkış kodu 1)"""
import sys, json
from playwright.sync_api import sync_playwright
ROTALAR = sys.argv[1:] or ["", "sor", "ayet/2/255", "sureler", "sure/36", "dinle", "hatim", "kaza", "namaz", "imsakiye", "kible",
                           "tesbih", "saat", "sofra", "carsi", "miras", "rehber", "hutbe", "menu", "ayarlar"]
JS = r"""() => {
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const rgba = (s) => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
  const karis = (u, a) => [u[0]*u[3] + a[0]*(1-u[3]), u[1]*u[3] + a[1]*(1-u[3]), u[2]*u[3] + a[2]*(1-u[3]), 1];
  function zemin(el) {
    const kat = [];
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage && cs.backgroundImage !== "none" && !/^url\(.*\.svg|data:image\/svg/.test(cs.backgroundImage) && kat.length === 0 && /gradient|url/.test(cs.backgroundImage)) {
        if (!/gradient\(\s*180deg,\s*rgba\(0, 0, 0, 0\)/.test(cs.backgroundImage)) return null;
      }
      const c = rgba(cs.backgroundColor); if (c && c[3] > 0) { kat.push(c); if (c[3] >= .99) break; }
    }
    let z = [255, 255, 255, 1];   // sayfanın altı
    for (let i = kat.length - 1; i >= 0; i--) z = karis(kat[i], z);
    return z;
  }
  const sorun = [], gorulen = new Set();
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) {
    const t = n.textContent.trim(); if (t.length < 2) continue;
    const el = n.parentElement; if (!el || gorulen.has(el)) continue; gorulen.add(el);
    const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue;
    const cs = getComputedStyle(el); if (cs.visibility === "hidden" || +cs.opacity === 0) continue;
    let gizli = false; for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.display === "none" || +s.opacity === 0) { gizli = true; break; } } if (gizli) continue;
    const y = rgba(cs.color); const z = zemin(el); if (!y || !z) continue;
    const yz = karis(y, z), a = lum(yz), b = lum(z), oran = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    const px = parseFloat(cs.fontSize), kalin = +cs.fontWeight >= 700, buyuk = px >= 24 || (kalin && px >= 18.66);
    const esik = buyuk ? 3 : 4.5;
    if (oran < esik) sorun.push({ yazi: t.slice(0, 60), oran: +oran.toFixed(2), esik, renk: cs.color, zemin: `rgb(${z.slice(0,3).map(Math.round)})`, sinif: (el.className || el.tagName).toString().slice(0, 40) });
  }
  return sorun;
}"""
toplam = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for tema in ("aydinlik", "gece"):
        ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR", geolocation={"latitude": 41.02, "longitude": 29.01}, permissions=["geolocation"])
        ctx.add_init_script("localStorage.setItem('mranduv.dil','tr'); localStorage.setItem('yr:rehber', JSON.stringify({bitti:true}));"
                            f"if(!localStorage.getItem('settings')) localStorage.setItem('settings', JSON.stringify({{konum:{{lat:41.02,lon:29.01,t:Date.now()}}, gece:{'true' if tema=='gece' else 'false'}}}));")
        pg = ctx.new_page(); pg.goto("http://localhost:8765/index.html"); pg.wait_for_timeout(2500)
        for r in ROTALAR:
            pg.goto(f"http://localhost:8765/index.html#/{r}"); pg.wait_for_timeout(800)
            s = pg.evaluate(JS)
            if s: toplam[f"{tema} #/{r}"] = s
        ctx.close()
    b.close()
json.dump(toplam, open("/tmp/kontrast.json","w"), ensure_ascii=False)
for k, v in toplam.items():
    print(k)
    for x in v[:12]: print("   ", x)
print("okunurluk:", "sorun yok" if not toplam else f"{sum(map(len, toplam.values()))} yazı eşiğin altında")
sys.exit(1 if toplam else 0)
