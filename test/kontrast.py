"""Okunurluk denetimi (Emre'nin kuralı, 21 Aralık 2026: "beyaz arka plana beyaz yazı fontundan vazgeç, genel kural"; G154).
Görünen her yazı, gerçekte üstünde durduğu zeminle WCAG kontrast oranına göre ölçülür: normal yazı en az 4,5, büyük/kalın en az 3.
Aydınlık ve koyu (Gece) tema; 390x844, 844x390 ve 1280x800. Bütün ekranlar, Tesbih/Saat/Sofra modüllerinin (iframe) içi,
pencereler, ipucu kartları, uyarılar ve Bugün sahnesinin günün her vaktindeki hâli.
Nasıl ölçer:
- Gradyanda renk durakları tek tek denenir (ortalama alınmaz), yarı saydam katmanlar ve opacity üst üste bindirilir; en kötüsü sayılır.
- Yazı kutuları (değer ve ipucu yazısı) ile ::before/::after yazıları da ölçülür.
- Fotoğraf, tuval ya da SVG çizimi üstündeki yazıda yazının bastığı pikseller bulunur, yazı gizlenip altları okunur (en zor %10'u).
- Her ekranın görünür olması ŞART bir seçicisi (sart) vardır; o yoksa "EKRAN AÇILMADI" bulgusudur. kok verilirse yazı sayısı yalnız onun içinden sayılır:
  açılmayan pencerenin yerine arkadaki ekran ölçülüp yeşil kalmasın. Ölçülemeyen yazı ve sayfa hatası da bulgudur.
- Tuvalin İÇİNE çizilen yazı (saat kadranları) ölçülemez; ekran görüntüsünde gözle denetlenir. Kapalı (disabled) düğme sayılmaz.
Kullanım: python3 test/kontrast.py [rota ...]   (8765'te sunucu yoksa kendisi açar; KARE=klasör ekran görüntüsü bırakır, BOY=390x844 tek boy ölçer)
Sorun varsa ya da bir ekran ölçülemezse çıkış kodu 1."""
import base64, collections, json, os, socket, sys, threading
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
ADRES = "http://localhost:8765"
ROTALAR = ["", "sor", "ara?q=sab%C4%B1r", "ara?q=sab%C4%B1r&t=ozet", "ayet/2/255", "sureler", "sure/36", "dinle", "dualar", "hatim", "kaydedilenler", "kaza", "namaz",
           "imsakiye", "kible", "carsi", "carsi/r/gida", "carsi/r/saat", "carsi/liste", "carsi/sepet", "miras", "zekat", "rehber", "hutbe", "menu", "ayarlar"]
BOYLAR = [tuple(map(int, b.split("x"))) for b in os.environ.get("BOY", "390x844 844x390 1280x800").split()]
MODULLER = ["tesbih", "saat", "sofra"]
JS = r"""(kok) => {
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const oranla = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const renkler = (s) => [...s.matchAll(/rgba?\(([^)]+)\)/g)].map((m) => { const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; });
  const kar = (u, a) => [0, 1, 2].map((i) => u[i]*u[3] + a[i]*(1-u[3]));
  const karis = (u, a, o) => [0, 1, 2].map((i) => u[i]*o + a[i]*(1-o));
  const tekil = (l) => l.filter((v, i) => l.findIndex((o) => o.join() === v.join()) === i).slice(0, 48);
  const bol = (s) => { const r = []; let d = 0, b = 0; for (let i = 0; i < s.length; i++) { if (s[i] === "(") d++; else if (s[i] === ")") d--; else if (s[i] === "," && !d) { r.push(s.slice(b, i)); b = i + 1; } } r.push(s.slice(b)); return r.map((x) => x.trim()); };
  const onb = new Map();
  function bilgi(e) {   // öğenin kendi zemin katmanları (alttan üste), saydamlığı, resimli mi
    if (onb.has(e)) return onb.get(e);
    const cs = getComputedStyle(e), kat = [], c = renkler(cs.backgroundColor)[0]; let resim = false;
    if (c && c[3] > 0) kat.push([c]);
    for (const x of bol(cs.backgroundImage).reverse()) {
      if (/gradient/.test(x)) kat.push(renkler(x));
      else if (/^url\(/.test(x) && !/^url\("data:image\/svg/.test(x)) resim = true;   // gömülü SVG yalnız ince süs örgüsü
    }
    const b = { e, kat, kirpar: /^(HTML|BODY)$/.test(e.tagName) || cs.overflowX !== "visible" || cs.overflowY !== "visible", op: +cs.opacity, sabit: cs.position === "fixed", resim, dolu: kat.some((k) => k.every((r) => r[3] >= .99)) };
    onb.set(e, b); return b;
  }
  const gorunur = (e) => { for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === "none" || +s.opacity === 0) return false; } return getComputedStyle(e).visibility !== "hidden"; };
  // Üst öğenin zemini, yazı onun kutusundan taşıyorsa (çubuğun altındaki etiket) yazının altında değildir; kaydırılan/kırpan kutudan yazı taşamaz
  const altinda = (b, r) => { const q = b.e.getBoundingClientRect(), x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2; return b.kirpar || (x >= q.left - 1 && x <= q.right + 1 && y >= q.top - 1 && y <= q.bottom + 1) ? b : { ...b, kat: [], dolu: false, resim: false }; };
  // Ekranı kaplayan pencere perdesi açıkken yalnız pencerenin içi görünür; arkadaki ekran kendi adımında ölçülür
  const perde = [...document.querySelectorAll("body *")].filter((e) => { const r = e.getBoundingClientRect(); return r.width >= innerWidth * .95 && r.height >= innerHeight * .95 && getComputedStyle(e).position === "fixed" && bilgi(e).kat.length && gorunur(e); }).pop();
  function ciftler(zincir, y) {   // [yazı, zemin] renk çiftleri: her katmanın her rengi, üst üste
    const n = zincir.length, m = zincir.findIndex((b) => b.op < 1); let s = 0, taban = [[255, 255, 255]];
    for (let i = 0; i < n && (m < 0 || i < m); i++) if (zincir[i].dolu) s = i;
    zincir.forEach((b, i) => { if (b.sabit && i > s && (m < 0 || i <= m)) { s = i; taban = [[255, 255, 255], [0, 0, 0]]; } });   // sabit katman her şeyin üstüne gelebilir
    const git = (i, p) => {
      let z = [p]; for (const k of zincir[i].kat) z = tekil(z.flatMap((a) => k.map((u) => kar(u, a))));
      let c = i === n - 1 ? z.map((b) => [kar(y, b), b]) : z.flatMap((b) => git(i + 1, b));
      if (zincir[i].op < 1) c = c.map(([t, b]) => [karis(t, p, zincir[i].op), karis(b, p, zincir[i].op)]);
      return c;
    };
    return taban.flatMap((p) => git(s, p));
  }
  const cizimler = [...document.querySelectorAll("img, canvas, video, svg")].filter((e) => !e.parentElement.closest("svg") && gorunur(e)).map((e) => [e, e.getBoundingClientRect()]).filter(([, r]) => r.width > 40 && r.height > 40);
  function cizimUstu(el, r) {   // yazının altında (kardeş) fotoğraf/tuval/çizim var ve arada dolu zemin yok mu
    if (el.closest("svg")) return true;
    for (const [c, q] of cizimler) {
      if (el.contains(c)) continue;
      const en = Math.min(r.right, q.right) - Math.max(r.left, q.left), boy = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
      if (en <= 0 || boy <= 0 || en * boy < r.width * r.height * .25) continue;
      let dolu = false; for (let e = el; e && !e.contains(c); e = e.parentElement) if (altinda(bilgi(e), r).dolu) { dolu = true; break; }
      if (!dolu) return true;
    }
    return false;
  }
  const sorun = [], piksel = [], gorulen = new Set(); let olculen = 0;
  document.querySelectorAll("[data-okz]").forEach((e) => e.removeAttribute("data-okz"));
  function olc(el, t, cs, ek = "") {
    const yazi = t.replace(/\p{Emoji_Presentation}|\p{Emoji}\uFE0F|[\s\u200d]/gu, ""); if (!yazi) return;   // renkli emoji yazı rengini kullanmaz
    const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1 || r.right + scrollX <= 0 || !gorunur(el) || (perde && !perde.contains(el))) return;
    const svg = el.closest("svg"), boya = svg ? cs.fill : cs.color, y = renkler(boya)[0];
    const px = parseFloat(cs.fontSize) * (svg && el.getScreenCTM ? el.getScreenCTM().a : 1), esik = px >= 24 || (+cs.fontWeight >= 700 && px >= 18.66) ? 3 : 4.5;
    const k = { yazi: (ek + t).slice(0, 60), esik, renk: boya, sinif: el.tagName.toLowerCase() + "." + (el.getAttribute("class") || "").slice(0, 40) };
    if (!y) { sorun.push({ ...k, oran: 0, zemin: "yazı rengi çözülemedi" }); return; }
    if (y[3] === 0) return;
    if (!kok || el.closest(kok)) olculen++;
    const zincir = []; for (let e = el; e; e = e.parentElement) zincir.unshift(altinda(bilgi(e), r));
    if (cizimUstu(el, r) || zincir.some((b, i) => b.resim && !zincir.slice(i + 1).some((x) => x.dolu))) {
      const op = zincir.reduce((o, b) => o * b.op, 1); el.setAttribute("data-okz", piksel.length); piksel.push({ ...k, y: [y[0], y[1], y[2], y[3] * op] }); return;
    }
    let kotu = null; for (const [a, b] of ciftler(zincir, y)) { const o = oranla(a, b); if (!kotu || o < kotu[0]) kotu = [o, b]; }
    if (kotu[0] < esik) sorun.push({ ...k, oran: +kotu[0].toFixed(2), zemin: `rgb(${kotu[1].map(Math.round)})` });
  }
  const pasif = (el) => { for (let e = el; e; e = e.parentElement) if (e.disabled) return true; return false; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) {
    const t = n.textContent.trim(), el = n.parentElement;
    if (!t || !el || gorulen.has(el) || /^(SCRIPT|STYLE|OPTION|TITLE|TEXTAREA)$/i.test(el.tagName) || pasif(el)) continue;
    gorulen.add(el); olc(el, t, getComputedStyle(el));
  }
  for (const el of document.querySelectorAll("input, textarea, select")) {
    if (pasif(el) || /^(checkbox|radio|range|color|file|hidden|button)$/.test(el.type)) continue;
    const v = el.tagName === "SELECT" ? el.selectedOptions[0]?.textContent.trim() : el.value;
    if (v) olc(el, v, getComputedStyle(el), "[değer] ");
    if (el.placeholder) { const ps = getComputedStyle(el, "::placeholder"); olc(el, el.placeholder, { color: ps.color, fontSize: ps.fontSize, fontWeight: ps.fontWeight }, "[ipucu] "); }
  }
  for (const el of document.querySelectorAll("body *")) for (const p of ["::before", "::after"]) {
    const cs = getComputedStyle(el, p), m = /^"(.*[\p{L}\p{N}].*)"$/u.exec(cs.content); if (m) olc(el, m[1], cs, `[${p}] `);
  }
  return { olculen, sorun, piksel };
}"""
# yazı bir kez parlak mor (hangi piksellere bastığı), bir kez saydam (altında ne var) çekilir
GIZLE = "[data-okz], [data-okz] * { color: var(--okz) !important; fill: var(--okz) !important; text-shadow: none !important; transition: none !important } :root { --okz: #f0f } :is(.nav, .toast, .rh-kart, #oynatici, .tipcard):not([data-okz]):not(:has([data-okz])) { visibility: hidden !important }"
PIKSEL = r"""async ([cekim, kutular, liste]) => {
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126*f(c[0]) + .7152*f(c[1]) + .0722*f(c[2]); };
  const oku = async (k) => { const im = new Image(); im.src = "data:image/png;base64," + k; await im.decode(); const c = document.createElement("canvas"); c.width = im.width; c.height = im.height; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(im, 0, 0); return x; };
  const sonuc = [], ac = []; for (const c of cekim) ac.push(await Promise.all(c.map(oku)));
  for (let i = 0; i < liste.length; i++) {
    if (!kutular[i]) { sonuc.push(null); continue; }
    const [n, ...q] = kutular[i], [m, d] = ac[n].map((x) => x.getImageData(...q).data), y = liste[i].y, o = [], mor = (p, j) => Math.abs(p[j] - 255) + p[j+1] + Math.abs(p[j+2] - 255);
    for (let j = 0; j < d.length; j += 4) { if (mor(d, j) - mor(m, j) < 120) continue; const b = [d[j], d[j+1], d[j+2]], a = lum([0,1,2].map((k) => y[k]*y[3] + b[k]*(1-y[3]))), z = lum(b); o.push([(Math.max(a, z) + .05) / (Math.min(a, z) + .05), b]); }
    o.sort((p, q) => p[0] - q[0]); sonuc.push(o[Math.floor(o.length * .1)]);
  }
  return sonuc;
}"""


def bulgu(yazi, zemin): return dict(yazi=yazi, oran=0, esik=1, renk="", zemin=zemin, sinif="")


class Olcum:
    def __init__(self, tema, boy):
        self.tema, self.boy, self.sorun, self.say = tema, boy, [], collections.Counter()
        self.ad = f"{tema} {boy[0]}x{boy[1]}"

    def olc(self, pg, ekran, sart, en_az=3, cerceve=None, kok=None):
        """Bir çerçeveyi ölçer. sart: görünür olması gereken seçici (ekran/pencere gerçekten açıldı mı). kok: yazı sayısı yalnız bunun içinden. en_az: en az kaç yazı."""
        f = cerceve or pg.main_frame
        pg.wait_for_timeout(120)
        if os.environ.get("KARE"):
            pg.screenshot(path=os.path.join(os.environ["KARE"], "".join(c if c.isalnum() else "-" for c in f"{self.ad} {ekran}") + ".png"))
        if not f.locator(sart).first.is_visible():
            self.sorun.append((ekran, bulgu("EKRAN AÇILMADI", sart))); return
        s = f.evaluate(JS, kok); sorun = s["sorun"]
        if s["piksel"]:
            stil = f.add_style_tag(content=GIZLE); renk = lambda c: f.evaluate("c => document.documentElement.style.setProperty('--okz', c)", c)
            kalan = list(range(len(s["piksel"])))
            for zorla in (False, True):   # önce aynı kaydırma konumundakiler tek çekimi paylaşır; görünmeyen ya da tutmayan (yapışkan başlığın gölgesinde kalmış olabilir) tek tek ortaya kaydırılıp yeniden ölçülür
                cekim, kutular = [], []
                for i in kalan:
                    try:
                        e = f.query_selector(f'[data-okz="{i}"]'); k = e.bounding_box()
                        if zorla or not cekim or k["x"] < 0 or k["y"] < 0 or k["x"] + k["width"] > self.boy[0] or k["y"] + k["height"] > self.boy[1]:
                            e.evaluate("e => e.scrollIntoView({ block: 'center', inline: 'center' })"); k = e.bounding_box(); cift = []
                            for c in ("#f0f", "transparent"): renk(c); cift.append(base64.b64encode(pg.screenshot()).decode())
                            cekim.append(cift)
                        x, y = max(0, int(k["x"])), max(0, int(k["y"])); en, by = min(self.boy[0], int(k["x"] + k["width"]) + 1) - x, min(self.boy[1], int(k["y"] + k["height"]) + 1) - y
                        kutular.append([len(cekim) - 1, x, y, en, by] if en >= 1 and by >= 1 else None)
                    except Exception: kutular.append(None)   # ölçülürken yeniden çizilen öğe
                sonuc = pg.evaluate(PIKSEL, [cekim, kutular, [s["piksel"][i] for i in kalan]])
                for i, r in zip(kalan, sonuc):
                    k = s["piksel"][i]
                    if zorla and r and r[0] < k["esik"]: sorun.append({**k, "oran": round(r[0], 2), "zemin": f"görsel rgb({','.join(map(str, r[1]))})"})
                kalan = [i for i, r in zip(kalan, sonuc) if not r or (not zorla and r[0] < s["piksel"][i]["esik"])]
                if not kalan: break
            for i in kalan: sorun.append({**s["piksel"][i], "oran": 0, "zemin": "YAZI ÖLÇÜLEMEDİ (başka öğenin altında)"})
            stil.evaluate("e => { e.remove(); document.documentElement.style.removeProperty('--okz') }")
        self.say[ekran] += s["olculen"]
        if s["olculen"] < en_az: sorun.append(bulgu("EKRAN ÖLÇÜLEMEDİ", f"{kok or 'sayfa'}: {s['olculen']} yazı, en az {en_az} olmalı"))
        for x in sorun: self.sorun.append((ekran, x))


def ayar_js(tema):
    return """(() => { if (localStorage.getItem('settings')) return; const k = (a, v) => localStorage.setItem(a, JSON.stringify(v)), t = Date.now();
      localStorage.setItem('mranduv.dil', 'tr'); k('yr.rehber', { gor: {}, kapali: true });
      k('settings', { konum: { lat: 41.0225, lon: 29.0156, t }, otoKonum: false, gece: %s, vakit: { on: true }, ogut: true });
      k('saved', [1, 262]); k('kaza', { sabah: 3, ogle: 2 }); k('hatim', { done: [1, 2, 3], sayi: 1, son: { s: 2, a: 255 } }); k('carsi-liste', ['Q1202861']);
      k('carsi-sepet', [{ b: '8690504012345', tr: true, f: 42.5, n: 1, d: 'a', t, ad: 'Süt' }, { b: '4005900123456', tr: false, f: 80, n: 2, d: 'b', t, ad: 'Krem' }, { b: '4005900123457', tr: false, f: null, n: 1, d: 'a', t }]);
    })()""" % ("true" if tema == "gece" else "false")


def sayfa(b, tema, boy, saat="2026-12-24T14:10:00+03:00", o=None):
    ctx = b.new_context(viewport={"width": boy[0], "height": boy[1]}, locale="tr-TR", timezone_id="Europe/Istanbul",
                        color_scheme="dark" if tema == "gece" else "light", geolocation={"latitude": 41.0225, "longitude": 29.0156}, permissions=["geolocation"])
    ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith((ADRES, "data:", "blob:")) else r.abort())
    ctx.add_init_script(ayar_js(tema))
    pg = ctx.new_page()
    if o: pg.on("pageerror", lambda e: o.sorun.append(("sayfa hatası", bulgu(str(e)[:60], pg.url.rsplit("#", 1)[-1]))))
    pg.clock.install(time=saat)
    pg.goto(ADRES + "/index.html"); pg.wait_for_selector(".nav a"); pg.wait_for_timeout(1000)
    return ctx, pg


def git(pg, r):
    pg.evaluate("r => { location.hash = '#/' + r }", r); pg.wait_for_timeout(350)


def dokun(f, s, bekle=250):
    """Öğeye sayfanın içinden dokunur (üstte sabit çubuk olsa da çalışır). Yoksa hata verir: denetim ekranı sessizce atlamasın."""
    f.evaluate("s => { const e = document.querySelector(s); if (!e) throw new Error('öğe yok: ' + s); e.click(); }", s); f.page.wait_for_timeout(bekle)


def baslik(t): return f'.band h1:text-is("{t}")'


# her adresin, yalnız o ekranda görünen öğesi
SART = {"": ".sahne", "namaz": ".sahne", "sor": baslik("Ne öğrenmek istersin?"), "ara?q=sab%C4%B1r": ".tab.on:has-text('Ayetler')", "ara?q=sab%C4%B1r&t=ozet": ".tab.on:text-is('Özet')", "ayet/2/255": baslik("Ayet 255"),
        "sureler": baslik("Sureler"), "sure/36": ".sure-baslik", "dinle": baslik("Sesli meal"), "dualar": baslik("Kur'an'dan dualar"), "hatim": ".hz-grid", "kaydedilenler": baslik("Kaydedilenler"), "kaza": ".kz-row", "imsakiye": "table.ims",
        "kible": ".kb-wrap", "carsi": "#cb", "carsi/r/gida": baslik("Mutfak"), "carsi/r/saat": baslik("Saat"), "carsi/liste": baslik("Listem"), "carsi/sepet": baslik("Sepetim"), "miras": "#mr-main", "zekat": "#zk-sonuc",
        "rehber": ".rh-liste", "hutbe": ".hutbe-alinti", "menu": ".mn-row", "ayarlar": "[data-act=rh-sil]"}


def ana(o, pg, rotalar, tam):
    for r in rotalar:
        git(pg, r); o.olc(pg, "#/" + r, SART.get(r, "main.content"), 4 if r == "carsi/liste" else 8, kok="#app")
    if not tam: return
    git(pg, "carsi"); pg.fill("#cb", "8690504012344"); pg.fill("#cq", "a"); o.olc(pg, "Çarşı arama ve barkod", "#c-barkod-out .c-ok", 20, kok="#app")
    pg.fill("#cb", "8690504012341"); o.olc(pg, "Çarşı hatalı barkod", "#c-barkod-out .c-bad", 20, kok="#app"); pg.fill("#cb", "")
    git(pg, "carsi/r/gida"); dokun(pg.main_frame, "a[href^='#/carsi/m/']"); o.olc(pg, "Çarşı marka", "[data-act=c-liste]", 10, kok="#app")
    dokun(pg.main_frame, "[data-act=c-liste]"); o.olc(pg, "uyarı (toast)", ".toast", 1, kok=".toast")
    git(pg, "carsi/liste"); o.olc(pg, "Çarşı dolu liste", ".row .c-name", 8, kok="#app")
    git(pg, "miras")
    for sec in ("[data-act=mr-step][data-d='1']", "[data-act=mr-tog]", "[data-act=mr-olmus]"):
        for i in range(pg.locator(sec).count()): pg.evaluate("([s, i]) => document.querySelectorAll(s)[i]?.click()", [sec, i]); pg.wait_for_timeout(30)
    pg.fill("#mr-tutar", "3000000")
    pg.wait_for_timeout(200); o.olc(pg, "Miras dolu", "#mr-sonuc :text('TL')", 20, kok="#app")
    git(pg, "zekat")
    for k, v in (("nakit", "900000"), ("altinFiyat", "5000")): pg.fill(f"[data-act=zk][data-k={k}]", v)
    o.olc(pg, "Zekât sonucu", ".zk-sonuc.evet", 20, kok="#app")
    git(pg, "ayarlar"); dokun(pg.main_frame, "[data-act=rh-sil]"); o.olc(pg, "Verilerimi sil onayı", "[data-act=rh-sil]:has-text('Emin misin')", 20, kok="#app")
    git(pg, "kaza"); dokun(pg.main_frame, "[data-act=kaza-sifir]"); o.olc(pg, "Kaza sıfırlama onayı", "[data-act=kaza-sifir]:has-text('Emin misin')", 10, kok="#app")
    git(pg, "dinle"); dokun(pg.main_frame, "[data-dinle]", 500); o.olc(pg, "Kur'an oynatıcı açık", "#oynatici button", 2, kok="#oynatici")
    git(pg, "sure/36"); o.olc(pg, "Sure, oynatıcı açık", "#oynatici button", 2, kok="#oynatici")
    # ipucu kartları: rehber baştan
    git(pg, "ayarlar"); dokun(pg.main_frame, "[data-act=rh-bastan]", 500)
    for r in ("", "sor", "sureler", "tesbih", "saat", "sofra", "carsi", "miras", "ayarlar"):
        git(pg, r); pg.wait_for_selector(".rh-kart"); o.olc(pg, "ipucu kartı #/" + r, f".rh-kart[data-ekran={r or 'bugun'}]", 5, kok=".rh-kart")
    git(pg, "rehber"); o.olc(pg, "rehber, görülmemiş ipuçları", ".rh-sat.yeni", 20, kok="#app")


def modul(pg, ad):
    git(pg, ad); e = pg.wait_for_selector("iframe.modul"); f = e.content_frame(); f.wait_for_load_state(); pg.wait_for_timeout(500); return f


def tesbih(o, pg):
    f = modul(pg, "tesbih"); m = lambda ad, sart, n=5, kok=None: o.olc(pg, "Tesbih " + ad, sart, n, f, kok)
    m("açılış", "#ring", 40)
    for b, sart in (("mEsma", "#zlist.long li"), ("mSerbest", "#zlist:not(.long) li"), ("mTesbihat", "#seq > *")): dokun(f, "#" + b); m(b, f"body:has(#{b}[aria-pressed=true]) {sart}", 40)
    f.evaluate("() => { for (let i = 0; i < 33; i++) document.querySelector('#ring').click() }"); m("tur bitti, uyarı", "#toast", 1, "#toast")
    dokun(f, "#tgtOzel"); dokun(f, "#reset"); m("sıfırlama onayı", "#confirm", 3, "#confirm"); m("özel hedef", "#tgtSayi", 1, "#tgtGir"); dokun(f, "#noReset")
    dokun(f, "#newDesign"); m("tasarım penceresi", "#designer", 40, "#designer"); dokun(f, "#dUsta"); m("usta kartı", "#usta", 15, "#usta"); dokun(f, "#uClose")
    dokun(f, "#dSave"); m("kendi tasarımı", "#designs li", 2, "#designs")
    dokun(f, "#focusBtn"); m("odak modu", "body.focus #exitFocus"); f.evaluate("document.body.classList.add('night'); document.body.classList.toggle = () => {}"); m("odak modu gece", "body.focus.night #exitFocus")


def saat(o, pg):
    f = modul(pg, "saat"); m = lambda ad, sart, n=5, kok=None: o.olc(pg, "Saat " + ad, sart, n, f, kok)
    dokun(f, "#wPlus"); m("açılış, uyarı", "#v-saat", 20, "#v-saat")
    for t in ("kadran", "tasarla", "hatir", "gelen", "arac", "ayar"): f.evaluate("t => go(t)", t); pg.wait_for_timeout(250); m(t, f"#v-{t}", 2 if t == "gelen" else 5, f"#v-{t}")
    f.evaluate("go('arac')"); dokun(f, "#swStart"); dokun(f, "#swLap"); m("araçlar, tur", "#swLaps tr", 30, "#v-arac")
    f.evaluate("go('tasarla')"); dokun(f, "#d-save"); m("uyarı", ".toast", 1, ".toast"); f.evaluate("go('kadran')"); m("galeri, kendi kadranı", "#gallery [data-del]", 10, "#v-kadran")
    f.evaluate("go('hatir')")
    ov = (".ov .panel #e-save", 8, ".ov .panel")
    for t in f.evaluate("Object.keys(TYPES).filter(k => k !== 'prayer')"): dokun(f, f"#types [data-new={t}]"); m("düzenleyici " + t, *ov); dokun(f, "#e-cancel")
    dokun(f, "#remList [data-edit]"); m("düzenleyici kayıtlı", *ov); dokun(f, "#e-cancel")
    dokun(f, "#types [data-new=water]"); dokun(f, ".ov [data-day]:not(.on)"); m("düzenleyici gün seçili", ".ov [data-day].on", *ov[1:]); dokun(f, "#e-cancel")
    f.evaluate("fire({ type: 'water', subj: 'Su iç', body: 'Bir bardak su.', sound: 'damla', short: 'Su' })"); pg.wait_for_timeout(300); m("alarm penceresi", ".ov.alarm .subj", 5, ".ov.alarm")
    simge = f.evaluate("[...document.querySelectorAll('.panel>h2>svg')].map(e => e.getBoundingClientRect().width)")
    if simge != [20]: o.sorun.append(("Saat alarm penceresi", bulgu("BAŞLIK SİMGESİ BÜYÜK", f"{simge} px")))
    f.evaluate("document.querySelector('.ov.alarm').remove(); alarmQ.length = 0; go('gelen')"); m("gelen kutusu, okunmamış", ".mail.u", 2, "#inbox")
    dokun(f, "[data-mail]"); m("gelen kutusu, açık mesaj", ".mail .body", 1, ".mail .body")
    f.evaluate("openNight()"); m("gece masası", ".night .hint", 1, ".night")


SOFRA_VERI = """() => { S.profile = normDraft({ name: 'Deneme', sex: 'f', age: 35, height: 165, weight: 72, targetW: 60, waist: 90, job: 'desk', goal: 'lose', rate: .5, preg: 'no', diet: 'veg', conds: ['diab'], allergies: ['g', 'm'], allergyOther: '', dislikes: '', stepGoal: 8000 });
  S.mode = 'prog'; const bugun = dk(new Date());
  [[0, 1500, 5000], [1, 2600, 500], [2, 300, 12000], [4, 1700, 8000], [5, 900, 2000]].forEach(([g, kc, ad], i) => { const k = addDays(bugun, -g), d = day(k); d.water = 400 * (i + 1); d.wlog = [{ t: Date.now(), ml: 250 }]; d.steps = ad;
    d.meals.b.push({ id: uid(), name: 'Simit', g: 100, kcal: kc, p: 30, c: 60, f: 20, fib: 12, src: 'db', al: ['g'] }); d.photos.push({ id: uid(), slot: 'b', thumb: '', comment: 'Dengeli', score: 3 + 2 * i, tips: ['Yeşillik ekle'], alw: ['Gluten'] });
    d.ex.push({ id: EX[0][0], name: EX[0][1], min: 30, kcal: 90 }); });
  for (let i = 0; i < 4; i++) S.weights.push({ d: addDays(bugun, -7 * i), kg: 72 + i });
  upsertLog('bp', bugun, { s: 145, di: 92 }); upsertLog('bp', bugun, { s: 131, di: 82 }); upsertLog('glu', bugun, { v: 105 }); upsertLog('sleep', bugun, { h: 6 }); upsertLog('waist', bugun, { cm: 90 });
  pushMsg('📊', 'Koç', 'Gün raporu', 'Kalori hedefinde.', { ai: 'Yarın sebze ekle.' }); pushMsg('⚙️', 'Sistem', 'Profil', 'Okundu', { read: true }); }"""


def sofra(o, pg):
    f = modul(pg, "sofra"); js = lambda s: (f.evaluate(s), pg.wait_for_timeout(150)); m = lambda ad, sart, n=5, kok="#app": o.olc(pg, "Sofra " + ad, sart, n, f, kok)
    m("ana menü", "#bHelp", 8); js("U.menuTab = 'prog'; render()"); m("ana menü, program", ".btn[onclick='newProfile()']", 8); js("U.screen = 'lang'; render()"); m("dil", ".langbtn", 2)
    js("newProfile(); onbNext()"); m("kurulum hatası", "#app .warn", 8)
    js("Object.assign(U.draft, { name: 'Deneme', age: 35, height: 165, weight: 72, targetW: 45, waist: 90, stepGoal: 8000 }); U.onbErr = ''")
    for i in range(6): js(f"U.onb = {i}; render()"); m(f"kurulum {i + 1}", f".steps i.on:nth-child({i + 1})", 8)
    sekme = f.evaluate("TABS.map(t => t[0])"); ust = lambda i: f"nav.side .nb:nth-child({i + 1}).on"
    js("U.screen = 'app'; S.mode = 'free'; render()")
    for i, t in enumerate(sekme): js(f"go('{t}')"); pg.wait_for_timeout(300); m(f"serbest {t}", ust(i), 12); f.evaluate(f"'{t}' in TIPS") and m(f"ipucu kartı {t}", ".tipcard", 2, ".tipcard")
    js("(" + SOFRA_VERI + ")(); go('plan'); genPlanOffline()")
    for i, t in enumerate(sekme): js(f"go('{t}')"); m(f"program {t}", ust(i), 12)
    for y in (0, 46, 54, 100): js(f"day(U.date).water = Math.ceil(waterTarget(U.date) * {y} / 100); go('water')"); m(f"su %{y}", f'svg text:text-is("{y}%")', 12)   # yüzde yazısı suyun üstünde de altında da okunur
    js("go('ov'); setOruc(U.date, true)"); m("oruç uyarısı", "#toast.show", 1, "#toast"); m("oruç günü", "#app .chip.grn", 12); js("setOruc(U.date, false)")
    js("shiftDate(-1)"); m("dün", ".datenav button:last-child:enabled", 12); js("U.date = dk(new Date()); go('meals')")
    for ad, sart, ac in (("besin ara", "#sres table", "openSearch('b')"), ("elle gir", "#mn", "openManual('b')"), ("fotoğraf", "#pprev + .small", "openPhoto('b')"), ("barkod", "#bkod", "openBarcode('b')"), ("barkod hatası", "#bout .warn", "bkAra('12')"),
                         ("barkod sonucu", "#bkc", "BK.urun = { ad: 'Yulaf', marka: 'Örnek', kcal: 370, p: 13, c: 60, f: 7, fib: 10, porsiyon: 40, al: ['g'] }; bkGoster()"),
                         ("analiz", "#pout .photo", "openModal('Analiz', '<div id=pout></div>'); showAnalysis({ items: [{ name: 'Çorba', grams: 200, kcal: 150, confidence: 'yüksek' }, { name: 'Ekmek', grams: 50, kcal: 130, confidence: 'düşük' }], comment: 'İyi', score: 6, tips: ['Su iç'], allergenWarnings: ['Gluten'], allergenCodes: ['g'] }, 'photo', 'b'); PH.res.items[1].on = false; renderAnalysis()"),
                         ("mesaj", "#aicom .info", "openMsg(S.inbox.find(x => x.ai).id)"), ("okunmuş mesaj", "h3:text-is('Profil')", "openMsg(S.inbox.find(x => x.title === 'Profil').id)"), ("yardım", "table.fm", "openHelp()"), ("silme onayı", ".btn[onclick='doReset()']", "resetAsk()"), ("gün raporu", "h3", "devam()")):
        try: js("closeModal()" if not ad.startswith("barkod ") else "0"); js(ac)
        except Exception as e: o.sorun.append(("Sofra pencere: " + ad, bulgu("PENCERE HATA VERDİ", str(e).splitlines()[0][:60])))
        m("pencere: " + ad, "#modal " + sart, 3 if "silme" in ad else 5, "#modal")   # her pencere kendi açılmalı, öncekinin yerine geçmesin
    js("closeModal(); toast('Deneme uyarısı')"); pg.wait_for_timeout(350); m("uyarı", "#toast.show", 1, "#toast")


def vakitler(b, tema, o):
    """Bugün sahnesi güneşin yüksekliğine göre dört fotoğraf arasında geçer; kerahat kartı ve bayram şeridi güne bağlıdır."""
    for ad, z in (("gece", "2026-12-24T03:30"), ("şafak", "2026-12-24T07:20"), ("güneş, kerahat", "2026-12-24T08:40"), ("kuşluk", "2026-06-24T10:00"), ("ikindi", "2026-12-24T15:20"), ("gün batımı", "2026-12-24T17:15"), ("akşam", "2026-12-24T18:10"),
                  ("Ramazan", "2027-02-20T14:00"), ("Ramazan gecesi", "2027-02-20T21:00"), ("dinî bayram", "2027-03-09T10:00"), ("millî bayram", "2026-10-29T10:00"), ("anma günü", "2026-11-10T09:05"), ("Cuma", "2026-12-25T12:00")):
        ctx, pg = sayfa(b, tema, o.boy, z + ":00+03:00", o); pg.wait_for_timeout(2300); o.olc(pg, f"#/ vakit: {ad}", ".sahne", 20, kok="#app")   # fotoğraf geçişi 2 sn
        if ad == "güneş, kerahat": o.olc(pg, "kerahat kartı", ".bg-kerahat", 1, kok=".bg-kerahat")
        if ad in ("dinî bayram", "millî bayram", "anma günü"): o.olc(pg, f"şerit: {ad}", ".bayram-serit", 1, kok=".bayram-serit")
        if ad in ("Ramazan", "dinî bayram"): git(pg, "imsakiye"); o.olc(pg, f"imsakiye: {ad}", "table.ims", 20, kok="#app")
        ctx.close()


def kos(is_):
    tema, boy, rotalar = is_; o = Olcum(tema, boy)
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx, pg = sayfa(b, tema, boy, o=o)
        ana(o, pg, [r for r in (rotalar or ROTALAR) if r not in MODULLER], not rotalar); ctx.close()
        for ad, is2 in (("tesbih", tesbih), ("saat", saat), ("sofra", sofra)):
            if rotalar and ad not in rotalar: continue
            ctx, pg = sayfa(b, tema, boy, o=o); is2(o, pg); ctx.close()
        if not rotalar and boy[0] == 390: vakitler(b, tema, o)
        b.close()
    return o


def sunucu():
    port = int(ADRES.rsplit(":", 1)[1])
    with socket.socket() as s:
        if s.connect_ex(("localhost", port)) == 0: return
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    class Sessiz(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    www = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "www")
    threading.Thread(target=ThreadingHTTPServer(("localhost", port), partial(Sessiz, directory=www)).serve_forever, daemon=True).start()


if __name__ == "__main__":
    sunucu(); isler = [(t, boy, sys.argv[1:]) for boy in BOYLAR for t in ("aydinlik", "gece")]
    toplam, gorulen = {}, set()
    with ThreadPoolExecutor(2) as h:
        for o in h.map(kos, isler):
            print(f"== {o.ad}: {len(o.say)} ekranda {sum(o.say.values())} yazı ölçüldü, {len(o.sorun)} bulgu")
            for ekran, x in o.sorun:
                toplam.setdefault(f"{o.ad} {ekran}", []).append(x)
                a = (o.tema, x["yazi"], x["sinif"], x["renk"], x["zemin"], "" if x["oran"] else ekran)
                if a not in gorulen: gorulen.add(a); print(f"   {ekran}: {x['oran']} < {x['esik']}  {x['sinif']}  \"{x['yazi']}\"  {x['renk']} / {x['zemin']}")
    json.dump(toplam, open("/tmp/kontrast.json", "w"), ensure_ascii=False)
    print("okunurluk:", "sorun yok" if not toplam else f"{sum(map(len, toplam.values()))} yazı eşiğin altında ({len(gorulen)} ayrı)")
    sys.exit(1 if toplam else 0)
