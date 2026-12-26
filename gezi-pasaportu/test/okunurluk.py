"""Gezi Pasaportu okunurluk denetimi (G154): her yazı gerçekte üstünde durduğu zemine göre ölçülür (normal 4,5; büyük/kalın 3).
Aydınlık ve koyu tema × Türkçe ve İngilizce × 390x844, 844x390, 1280x800; bütün sekmeler, pencereler, ipucu kartları, uyarılar.
Ölçüm gövdesi Yaşam Rehberi'nindir (../../test/kontrast.py); burada yalnız ekran gezintisi var. Her ekranın görünür olması şart bir seçicisi vardır:
açılmayan pencere, ölçülemeyen yazı ve sayfa hatası da bulgudur. Ayrıca: haritada gittim/hayal/ev rengi karadan en az 3 kat ayrılır,
Tema satırı (Otomatik cihazı izler, seçim kalıcı) çalışır, dışarıya istek gitmez, paketteki her yazı tipinin lisansı uygulamada yazar.
Kullanım: python3 test/okunurluk.py   (KARE=klasör ekran görüntüsü bırakır; BOY=390x844 DIL=tr TEMA=koyu tek düzen ölçer)
Sorun varsa çıkış kodu 1. Aynı anda tek tarayıcı açar."""
import glob, json, os, sys, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
GP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(GP), "test"))
import kontrast as K
from playwright.sync_api import sync_playwright
K.GIZLE += " :is(.tabbar, .fab):not([data-okz]):not(:has([data-okz])) { visibility: hidden !important }"
SEC = lambda ad, hepsi: os.environ.get(ad, hepsi).split()
BOYLAR = [tuple(map(int, b.split("x"))) for b in SEC("BOY", "390x844 844x390 1280x800")]


class Sessiz(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


SRV = ThreadingHTTPServer(("127.0.0.1", 0), partial(Sessiz, directory=os.path.join(GP, "www")))
threading.Thread(target=SRV.serve_forever, daemon=True).start()
ADRES = f"http://127.0.0.1:{SRV.server_port}"
VERI = {"surum": 1, "ev": "TR", "ulkeler": {"FR": {"d": "g", "s": ["Paris", "Nice"], "n": "Kahve"}, "ES": {"d": "g"}, "JP": {"d": "h"}, "IS": {"d": "h"}, "MT": {"d": "h"}, "VA": {"d": "g"}, "XN": {"d": "g", "s": ["Girne"]}}, "geziler": [
    {"id": "a", "ad": "Balayı", "bas": "2025-09-05", "bit": "2025-09-14", "yerler": [{"u": "TH", "s": ["Phuket"]}, {"u": "ID", "s": ["Canggu", "Ubud"]}], "kim": "Eşimle", "puan": 3, "not": "Pirinç tarlaları."},
    {"id": "b", "bas": "2026-09-12", "bit": "2026-09-15", "yerler": [{"u": "TR", "s": ["Sığacık"]}], "kim": "Eşimle", "puan": 4},
    {"id": "e", "yil": 2019, "yerler": [{"u": "NL", "s": ["Amsterdam"]}, {"u": "BE", "s": []}], "puan": 1}, {"id": "f", "yerler": [{"u": "CH", "s": ["Luzern"]}]},
    {"id": "i", "bas": "2018-08-01", "bit": "2018-08-10", "yerler": [{"u": "EG", "s": ["Kahire"]}, {"u": "MA", "s": []}]}, {"id": "k", "bas": "2015-03-01", "bit": "2015-03-04", "yerler": [{"u": "AU", "s": []}]},
    {"id": "j", "bas": "2017-02-01", "bit": "2017-02-10", "yerler": [{"u": "US", "s": ["New York"]}, {"u": "MX", "s": []}, {"u": "BR", "s": []}]}]}


def sayfa(b, o, dil, tema, veri=None, rehber=False, cihaz="light", ek=""):
    ctx = b.new_context(viewport={"width": o.boy[0], "height": o.boy[1]}, locale="tr-TR" if dil == "tr" else "en-GB", timezone_id="Europe/Istanbul", color_scheme=cihaz, service_workers="block")
    def yol(r):
        if r.request.url.startswith((ADRES, "data:", "blob:")): return r.continue_()
        o.sorun.append(("dış istek", K.bulgu(r.request.url[:60], "dışarıya istek gitmemeli"))); r.abort()
    ctx.route("**/*", yol)
    kur = {"gp.dil": dil, "gp.tema": tema, "gp.veri": veri and json.dumps(veri), "gp.rehber": None if rehber else '{"kapali":true}'}
    ctx.add_init_script("if (!localStorage.kuruldu) { localStorage.kuruldu = 1; for (const [k, v] of Object.entries(%s)) if (v) localStorage.setItem(k, v); }" % json.dumps(kur) + ek)
    pg = ctx.new_page(); pg.on("pageerror", lambda e: o.sorun.append(("sayfa hatası", K.bulgu(str(e)[:80], ""))))
    pg.goto(ADRES + "/index.html"); pg.wait_for_function("window.GP && window.SEHIRLER"); pg.add_style_tag(content="*{animation:none!important;transition:none!important}"); pg.wait_for_timeout(500)
    return ctx, pg


def dokun(pg, s, bekle=200): K.dokun(pg.main_frame, s, bekle)
def sekme(pg, s): dokun(pg, f"#tabbar [data-s={s}]", 250)


HARITA = """() => { const lum = (c) => { const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; const [r, g, b] = c.match(/[\\d.]+/g).map(Number); return .2126*f(r) + .7152*f(g) + .0722*f(b); };
  const oran = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); }, st = (s) => getComputedStyle(document.querySelector('#harita ' + s)), kara = st('.ulke:not(.g):not(.h):not(.e)').fill, o = {};
  for (const d of ['g', 'h', 'e']) { const c = st('.ulke.' + d); o[d] = +Math.max(oran(c.fill, kara), oran(c.stroke, kara)).toFixed(2); } return o; }"""


def gez(b, o, dil, tema):
    def m(ad, sart, n=5, kok="#ekran"):   # pencere açıkken arkadaki ekran (kendi adımında ölçülüyor) sayılmaz
        arka = kok in ("#sheet", ".sil-btn") and pg.add_style_tag(content="#ekran, .band, .tabbar, .fab { visibility: hidden !important }")
        o.olc(pg, ad, sart, n, None, kok); arka and arka.evaluate("e => e.remove()")
    tr = dil == "tr"
    # ilk açılış: dil sorusu
    ctx, pg = sayfa(b, o, None, tema); m("dil sorusu", ".dil-ekran", 6, ".dil-ekran"); ctx.close()
    # boş uygulama ve ipucu kartları
    ctx, pg = sayfa(b, o, dil, tema, rehber=True)
    for s in ("pasaport", "harita", "seyahat", "ulkeler", "bilgi"):
        sekme(pg, s); pg.wait_for_timeout(450); m("ipucu kartı " + s, f".rh-kart[data-ekran={s}]", 5, ".rh-kart")
        dokun(pg, "[data-rh=tamam]"); m("boş " + s, {"pasaport": ".karsila", "harita": ".harita-tam", "seyahat": ".bos", "ulkeler": ".u-satir", "bilgi": ".rh-ayar"}[s], 3)
    ctx.close()
    # dolu uygulama
    ctx, pg = sayfa(b, o, dil, tema, VERI, rehber=True); m("alt çubuk ve başlık", "#tabbar", 10, "#app"); dokun(pg, "[data-rh=kapat]")
    m("Pasaport", ".hero", 40); m("damgalar", ".damgalar svg text", 20, ".damgalar"); sekme(pg, "harita"); m("Harita", "#harita", 7)
    for f, x in pg.evaluate(HARITA).items():
        if x < 3: o.sorun.append(("Harita", K.bulgu(f"harita rengi .{f}", f"karadan {x} kat ayrılıyor, en az 3 olmalı")))
    dokun(pg, "[data-hf=hayal]"); m("Harita, hayal", "[data-hf=hayal].on", 7)
    sekme(pg, "seyahat"); m("Seyahatler", ".gezi .yildiz", 20)
    sekme(pg, "ulkeler"); m("Ülkeler", ".u-satir.h .isaret.on", 100)
    for f in ("gittim", "hayal"): dokun(pg, f"[data-uf={f}]"); m("Ülkeler, " + f, f"[data-uf={f}].on", 8)
    dokun(pg, "[data-uf=tumu]"); pg.fill("#ulkeAra", "pari"); m("Ülkeler, şehir arama", "[data-u-sehir]", 6); pg.fill("#ulkeAra", "zzzz"); m("Ülkeler, bulunamadı", ".bos", 3); pg.fill("#ulkeAra", "")
    dokun(pg, "[data-hayal=IT]", 100); m("uyarı", "#toast", 1, "#toast")
    sekme(pg, "bilgi"); m("Daha", "[data-tema-sec].on", 30); m("Lisanslar ve kaynaklar", ".lisanslar", 10, ".lisanslar")
    for i in range(pg.locator(".lisanslar summary").count()): pg.evaluate("i => { document.querySelectorAll('.lisanslar details')[i].open = true }", i)
    pg.wait_for_timeout(300); m("lisans metinleri", ".lisanslar pre:has-text('SIL OPEN FONT LICENSE')", 12, ".lisanslar")
    dokun(pg, "[data-rh=sil]"); m("Verilerimi sil onayı", ".rh-sil.onay", 1, ".rh-sil.onay")
    dokun(pg, "[data-rh=nasil]"); m("Nasıl kullanılır", "#sheet .rh-sat.yeni", 10, "#sheet"); dokun(pg, "#sheet .s-bas [data-kapat]")
    for k, n in (("TR", 8), ("FR", 10), ("JP", 7), ("TH", 10), ("DE", 6)):   # ev, gittim, hayal, seyahatli, işaretsiz
        sekme(pg, "ulkeler"); dokun(pg, f".u-satir [data-ulke={k}]"); m("Ülke sayfası " + k, f"#sheet .u-kapak", n, "#sheet")
        if k == "FR": pg.fill("#sehirGir", "ly"); m("Ülke sayfası, öneri", "#sehirOneri button", 12, "#sheet")
        dokun(pg, "#sheet .s-bas [data-kapat]")
    sekme(pg, "seyahat"); dokun(pg, ".gezi[data-gezi=a]"); m("Seyahat sayfası", "#sheet .sonfiyat .damga", 10, "#sheet")
    dokun(pg, "[data-duzenle]"); m("Seyahat formu, düzenle", "#sheet .puan-sec .on", 25, "#sheet"); dokun(pg, "[data-f-sil]"); m("Seyahat silme onayı", "#sheet .sil-btn.onay", 1, ".sil-btn"); dokun(pg, "#sheet .s-bas [data-kapat]")
    dokun(pg, "#fab"); m("Yeni seyahat", "#sheet #fUlke", 20, "#sheet"); pg.fill("#fUlke", "rom"); m("Yeni seyahat, öneri", "#fUlkeOneri button", 25, "#sheet"); dokun(pg, "#sheet .s-bas [data-kapat]")
    sekme(pg, "pasaport"); dokun(pg, ".sehir-cubuk"); pg.fill("#dSehir", "kyot"); m("Şehir yazma", "#dOneri button", 5, "#sheet"); dokun(pg, "#dOneri button"); m("Şehir eklendi", "#dEklenen .cip", 4, "#sheet")
    # uygulamadaki her yazı tipinin lisans satırı
    sekme_ad = {"barlow-condensed": "Barlow Condensed", "dm-sans": "DM Sans", "pacifico": "Pacifico"}
    dokun(pg, "#sheet .s-bas [data-kapat]"); sekme(pg, "bilgi"); satir = pg.locator(".lisanslar li").all_inner_texts()
    for d in sorted({os.path.basename(x).split("-latin")[0] for x in glob.glob(GP + "/www/fonts/*.woff2")}):
        ad = sekme_ad.get(d, d)   # ad, yapan ve kaynak aynı satırda; lisans metni kendi dosyasından açılıyor
        if not any(x.startswith(ad + " ·") and "Authors" in x and "github.com/" in x for x in satir): o.sorun.append(("Lisanslar", K.bulgu("yazı tipi satırı yok: " + d, "")))
        g = pg.locator(f".lisanslar details[data-lisans='{d}']")
        if g.count(): g.evaluate("e => { e.open = true }"); pg.wait_for_timeout(200)
        if not g.count() or "SIL OPEN FONT LICENSE" not in g.locator("pre").text_content(): o.sorun.append(("Lisanslar", K.bulgu("lisans metni açılmıyor: " + d, "")))
    ctx.close()
    # puan kartı yalnız telefonda çıkar: telefon kabuğu taklidi
    ctx, pg = sayfa(b, o, dil, tema, VERI, ek="window.Capacitor = { getPlatform: () => 'ios' }; localStorage.setItem('gp.gunler', '[\"a\",\"b\",\"c\"]')")
    pg.wait_for_timeout(2600); m("puan kartı", ".rh-puan", 5, ".rh-puan"); ctx.close()


def tema_dene(b, o):
    """Otomatik cihazı izler (açıkken de), elle seçim kalır, 'Verilerimi sil' Otomatik'e döndürür."""
    oku = lambda: pg.evaluate("[document.documentElement.dataset.tema, localStorage.getItem('gp.tema'), getComputedStyle(document.body).backgroundColor, document.querySelector('[data-tema-sec].on')?.textContent]")
    def bekle(ad, tema, kayit, dugme):
        s = oku(); parlak = sum(map(int, s[2][4:-1].split(","))) > 380
        if s[0] != tema or s[1] != kayit or parlak != (tema == "aydinlik") or (s[3] or "").strip() != dugme: o.sorun.append(("Tema", K.bulgu(ad, str(s))))
    ctx, pg = sayfa(b, o, "tr", None, VERI, cihaz="dark"); sekme(pg, "bilgi"); bekle("yeni oyuncu, koyu cihaz", "koyu", None, "Otomatik (Koyu)")
    pg.emulate_media(color_scheme="light"); pg.wait_for_timeout(150); bekle("cihaz açılınca", "aydinlik", None, "Otomatik (Aydınlık)")
    dokun(pg, "[data-tema-sec=koyu]"); bekle("Koyu seçilince", "koyu", "koyu", "Koyu"); pg.reload(); pg.wait_for_timeout(700); sekme(pg, "bilgi"); bekle("yeniden açılınca", "koyu", "koyu", "Koyu")
    pg.emulate_media(color_scheme="dark"); dokun(pg, "[data-tema-sec=aydinlik]"); bekle("Aydınlık, koyu cihazda", "aydinlik", "aydinlik", "Aydınlık")
    dokun(pg, "[data-rh=sil]"); dokun(pg, "[data-rh=sil]", 1000); sekme(pg, "bilgi"); bekle("Verilerimi sil sonrası", "koyu", None, "Otomatik (Koyu)"); ctx.close()


if __name__ == "__main__":
    toplam = 0; gorulen = set()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for boy in BOYLAR:
            for tema in SEC("TEMA", "aydinlik koyu"):
                for dil in SEC("DIL", "tr en"):
                    o = K.Olcum(f"{tema} {dil}", boy)
                    try: gez(b, o, dil, tema)
                    except Exception as e: o.sorun.append(("gezinti yarıda kaldı", K.bulgu(str(e).splitlines()[0][:120], "")))
                    if (tema, dil) == ("aydinlik", "tr"):
                        try: tema_dene(b, o)
                        except Exception as e: o.sorun.append(("Tema denemesi yarıda kaldı", K.bulgu(str(e).splitlines()[0][:120], "")))
                    toplam += len(o.sorun); print(f"== {o.ad}: {len(o.say)} ekranda {sum(o.say.values())} yazı ölçüldü, {len(o.sorun)} bulgu", flush=True)
                    for ekran, x in o.sorun:
                        a = (tema, x["yazi"] if not x["oran"] else "", x["sinif"], x["renk"], x["zemin"], "" if x["oran"] else ekran)
                        if a not in gorulen: gorulen.add(a); print(f"   {ekran}: {x['oran']} < {x['esik']}  {x['sinif']}  \"{x['yazi']}\"  {x['renk']} / {x['zemin']}")
        b.close()
    print("okunurluk:", "sorun yok" if not toplam else f"{toplam} bulgu ({len(gorulen)} ayrı)"); sys.exit(1 if toplam else 0)
