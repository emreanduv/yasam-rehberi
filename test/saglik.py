"""Sağlık kaydı cihazda kalır, "Verilerimi sil" gerçekten siler (gerçek uygulama, sahte iCloud ve telefon kabuğu, tek tarayıcı).
eski = Sofra'yı iCloud'a koyan yayındaki sürüm (test/esitle-v1.js, donmuş kopya: www/esitle.js yenilenince de eski cihazlar sınanır); yeni = bu depo. Her cihazın kendi iCloud kopyası var, çevrimiçi olunca eşitlenir.
Kullanım: python3 test/saglik.py   (WWW=klasör başka bir sürümü "yeni" diye sınar: düzeltmeden önceki kodda kırmızı)"""
import http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WWW = os.environ.get("WWW") or KOK + "/www"
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=WWW, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f"http://127.0.0.1:{srv.server_port}/"
def kayit(ad, tartı=80, gun="2026-12-01"): return json.dumps({"mode": "free", "profile": {"name": ad}, "days": {gun: {"water": 700, "meals": {}, "ex": []}}, "weights": [{"d": gun, "kg": tartı}], "hlog": {"bp": [{"id": ad, "d": gun, "s": 141, "di": 91}], "glu": []}, "updatedAt": 5}, ensure_ascii=False)
A, B2, YENI_A = kayit("Birinci"), kayit("İkinci", 71.3), kayit("Birinci sonra", 79)
KABUK = """(() => { if (window.top !== window) return; const d = []; window.__degisti = () => d.forEach((f) => f({}));
  const E = { oku: () => kabuk('oku', '{}').then(JSON.parse), yaz: (a) => kabuk('yaz', JSON.stringify(a.degerler)), addListener: (n, f) => d.push(f) };
  const Pr = { get: (a) => kabuk('pget', JSON.stringify(a)).then(JSON.parse), set: (a) => kabuk('pset', JSON.stringify(a)), clear: () => kabuk('pclear', '{}') };
  const LN = { getPending: async () => ({ notifications: [] }), cancel: async () => {}, checkPermissions: async () => ({ display: 'denied' }), addListener: () => {} };
  const P = { Esitle: E, Preferences: Pr, LocalNotifications: LN, YerAdi: { bul: async () => ({ ilce: 'Gizli ilçe', il: 'x' }), veriSil: () => kabuk('veriSil', '{}') } };
  window.Capacitor = { isNativePlatform: () => true, getPlatform: () => 'ios', isPluginAvailable: (n) => !!P[n], registerPlugin: (n) => P[n], Plugins: P }; })()"""
hata = 0
def h(ok, m):
    global hata; hata += not ok; print("tamam " if ok else "HATA  ", m, flush=True)
class Bulut:
    """iCloud sunucusu: son yazan kazanır"""
    def __init__(s): s.d = {}; s.cihaz = []
    def esitle(s):
        for _ in range(2):
            for c in s.cihaz:
                if c.cevrimici: s.d.update(c.bekleyen); c.bekleyen = {}
            for c in s.cihaz:
                if c.cevrimici: c.kv.update(s.d)
    def saglik(s): return any(isinstance((json.loads(v) or {}).get("v"), str) for k, v in s.d.items() if k.startswith("sofra.v1") and "tab" not in k and "tips" not in k)
class Cihaz:
    def __init__(s, b, bulut, eski, yerel=None, tam=False):
        s.eski, s.tam, s.bulut, s.kv, s.bekleyen, s.prefs, s.cagri, s.cevrimici = eski, tam, bulut, {}, {}, {}, [], True; bulut.cihaz.append(s)
        s.ctx = b.new_context(viewport={"width": 390, "height": 844}); s.ctx.route(lambda u: not u.startswith(URL), lambda r: r.abort())
        s.ctx.expose_function("kabuk", s.kabuk); s.ctx.add_init_script(KABUK); s.pg = None
        # tam: gerçek uygulama. Değilse yalnız index.html'in başındaki betikler (hızlı; sıra ve ayar gerçek dosyadan)
        s.ctx.route(URL + "cihaz.html", lambda r: r.fulfill(content_type="text/html", body=BAS_ESKI if s.eski else BAS_YENI))
        s.ctx.route(URL + "esitle-v1.js", lambda r: r.fulfill(content_type="text/javascript", path=KOK + "/test/esitle-v1.js"))
        s.ls = {"mranduv.dil": "tr"}
        if yerel: s.ls["sofra.v1"] = yerel
        p = s.ctx.new_page(); p.goto(URL + "ses-ayar.js"); p.evaluate("d => { for (const k in d) localStorage.setItem(k, d[k]); }", s.ls); p.close()
    def kabuk(s, ad, a):
        a = json.loads(a); s.cagri.append(ad)
        if ad == "oku": return json.dumps({"degerler": s.kv, "icloud": True})
        if ad == "yaz": s.kv.update(a); s.bekleyen.update(a)
        if ad == "pget": return json.dumps({"value": s.prefs.get(a["key"])})
        if ad == "pset": s.prefs[a["key"]] = a["value"]
        if ad == "pclear": s.prefs.clear()
    def ac(s, bekle=250):
        """uygulamayı kapatıp aç"""
        if s.pg: s.pg.close()
        if s.cevrimici: s.bulut.esitle()
        s.pg = s.ctx.new_page(); s.pg.goto(URL + ("index.html" if s.tam else "cihaz.html")); s.pg.wait_for_timeout(bekle)
        if s.cevrimici: s.bulut.esitle()
    def don(s):
        """iCloud değişikliği gelir, uygulamaya dönülür"""
        s.bulut.esitle(); s.pg.evaluate("() => { __degisti(); document.dispatchEvent(new Event('visibilitychange')); }"); s.pg.wait_for_timeout(200); s.bulut.esitle()
    def yaz(s, v): s.pg.evaluate("v => { const f = document.createElement('iframe'); document.body.append(f); f.contentWindow.localStorage.setItem('sofra.v1', v); f.remove(); }", v)   # Sofra iframe'de yazar
    def oku(s, k="sofra.v1"): return s.pg.evaluate("k => localStorage.getItem(k)", k)
    def sil_uygulama(s): s.pg.close(); s.ctx.close(); s.bulut.cihaz.remove(s)
import re
bas = open(WWW + "/index.html", encoding="utf-8").read()
YENI_B = "".join(re.findall(r"<script>[^<]*ESITLE_HARIC[^<]*</script>|<script src=\"(?:esitle|saglik-cihazda)\.js\"></script>", bas))
BAS_YENI, BAS_ESKI = (f"<!doctype html><meta charset=utf-8><body>{x}" for x in (YENI_B, '<script src="esitle-v1.js"></script>'))
def dunya(b, *c): g = Bulut(); return (g, *[Cihaz(b, g, *x) for x in c])
def kapat(*c):
    for x in c: x.ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or ("/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None))
    # iki cihaz, iki sıra: eski bir cihaz buluta koymuş, öbürü güncellenmiş
    for sira in ("önce yeni", "önce eski"):
        g, e, y = dunya(b, (True, A), (False, A)); e.ac(); h(g.saglik(), f"[{sira}] eski sürüm sağlık kaydını buluta koyuyor (sınama anlamlı)")
        for c in ((y, e, y, e) if sira == "önce yeni" else (e, y, e, y)): c.ac()
        h(not g.saglik(), f"[{sira}] bulutta sağlık kaydı kalmadı"); h(e.oku() == A and y.oku() == A, f"[{sira}] iki cihazda da kayıt duruyor")
        e.yaz(YENI_A); e.don(); e.ac(); e.don(); y.don(); h(e.oku() == YENI_A and y.oku() == A, f"[{sira}] eski cihazda yeni giriş duruyor, güncel cihazınki değişmedi"); h(not g.saglik(), f"[{sira}] yeni giriş buluta çıkmadı"); kapat(e, y)
    # güncel cihaz tek başına: hiçbir şey çıkmaz
    g, y = dunya(b, (False, A)); y.ac(); y.yaz(YENI_A); y.don(); y.ac(); h(not g.saglik() and y.oku() == YENI_A, "[tek cihaz] kayıt buluta gitmiyor, yerinde"); kapat(y)
    # güncelleme: aynı telefon eskiden yüklemiş, sonra yeni giriş yapmış
    g, y = dunya(b, (True, A)); y.ac(); y.yaz(YENI_A); y.eski = False; y.ac(); h(y.oku() == YENI_A and not y.oku("_sofra-buluttan"), "[güncelleme] kendi eski kopyası kaydı ezmedi, çoğaltılmadı"); h(not g.saglik(), "[güncelleme] bulut boş"); kapat(y)
    # yeniden kurulum: tek kopya bulutta
    g, e = dunya(b, (True, A)); e.ac(); e.sil_uygulama(); y = Cihaz(b, g, False); y.ac(); h(y.oku() == A, "[yeniden kurulum, yeni sürüm] kayıt geri geldi"); h(not g.saglik(), "[yeniden kurulum] sonra bulut boşaldı"); kapat(y)
    g, e = dunya(b, (True, A)); e.ac(); e.sil_uygulama(); y = Cihaz(b, g, False); y.cevrimici = False; y.ac(); y.cevrimici = True; y.don(); h(y.oku() == A and not g.saglik(), "[yeniden kurulum] iCloud geç gelince de kayıt geri geldi"); kapat(y)
    # Sofra yalnız açılmış (kayıt boş) ve iki farklı kayıt
    g, e, y = dunya(b, (True, A), (False, '{"mode":"free","days":{},"weights":[]}')); e.ac(); y.ac(); h(y.oku() == A, "[boş kayıt] buluttaki kayıt geldi"); kapat(e, y)
    g, e, y = dunya(b, (True, A), (False, B2)); e.ac(); y.ac(); s = json.loads(y.oku("_sofra-buluttan") or "[]"); h(y.oku() == B2 and s == [A] and e.oku() == A, "[farklı kayıt] yerel değişmedi, buluttaki cihazda saklandı"); h(not g.saglik(), "[farklı kayıt] bulut boş"); kapat(e, y)
    # çevrimdışı kalmış eski cihaz sonradan yükler
    g, e, y = dunya(b, (True, A), (False, B2)); e.cevrimici = False; e.ac(); y.ac(); e.cevrimici = True; e.don(); y.don(); e.don(); h(not g.saglik() and e.oku() == A and y.oku() == B2, "[çevrimdışı eski cihaz] geç yükleme de kaldırıldı, iki kayıt duruyor"); kapat(e, y)
    g, e, y = dunya(b, (True, A), (False, B2)); e.ac(); y.cevrimici = False; y.ac(); y.cevrimici = True; y.don(); e.don(); y.don(); h(not g.saglik() and e.oku() == A and y.oku() == B2, "[çevrimdışı güncel cihaz] sonra kaldırdı, iki kayıt duruyor"); kapat(e, y)
    # yer kalmadıysa bulut kopyasına dokunulmaz
    g, e, y = dunya(b, (True, A), (False, B2)); e.ac(); y.ctx.add_init_script("(() => { const s = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (k === '_sofra-buluttan') throw new Error('dolu'); s.call(this, k, v); }; })()"); y.ac(); h(g.saglik() and y.oku() == B2, "[yer yok] saklanamayan kopya bulutta bırakıldı"); kapat(e, y)
    # başka anahtarlar eskisi gibi eşitlenir
    g, y = dunya(b, (False, A)); y.pg = None; y.ac(); print("       buluta giden anahtarlar:", ", ".join(sorted(g.d)), "| bulut Sofra:", g.d.get("sofra.v1")); h("mranduv.dil" in g.d, "[öbür ayarlar] dil seçimi yine eşitleniyor"); kapat(y)

    # Verilerimi sil, gerçek uygulama: kayıt, konum ve kullanım günleri; buluttan ve yeni açılıştan geri gelmez
    g, e, y = dunya(b, (True, A), (False, B2, True)); e.ac()
    y.prefs.update({"settings": json.dumps({"konum": {"lat": 41.01, "lon": 28.97, "ad": "Gizli ilçe"}}), "yr.gunler": '["2026-11-01","2026-11-02"]', "widget": '{"lat":41.01}'})
    y.ac(3000); h("2026-11-01" in y.prefs.get("yr.gunler", "") and y.prefs["yr.gunler"].count("-") == 6, "[sil] kullanım günü eskisi gibi yazılıyor"); print("       gerçek uygulamada buluta giden:", ", ".join(sorted(k for k in g.d)))
    y.pg.evaluate("location.hash = '#/ayarlar'"); y.pg.wait_for_selector("[data-act=rh-sil]"); y.pg.wait_for_timeout(300)
    for _ in range(2): y.pg.evaluate("document.querySelector('[data-act=rh-sil]').click()"); y.pg.wait_for_timeout(400)
    y.pg.wait_for_timeout(2500); g.esitle(); h("veriSil" in y.cagri and y.cagri.index("veriSil") > y.cagri.index("pclear"), "[sil] kabuk fotoğrafları ve widget yerini siler")
    for ad in ("sildikten sonra", "yeniden açınca"):
        t = json.dumps(y.prefs, ensure_ascii=False); h("yr.gunler" not in y.prefs and "41.01" not in t and "Gizli" not in t, f"[sil] {ad} konum ve kullanım günü yok {sorted(y.prefs)}")
        h(y.oku() is None and y.oku("_sofra-buluttan") is None, f"[sil] {ad} Sofra kaydı yok"); y.ac(2500)
    h(e.oku() == A, "[sil] öbür cihazın kaydı silinmedi"); e.ac(); e.ac(); h(e.oku() == A, "[sil] öbür cihaz yeniden açılınca da duruyor"); kapat(e, y); b.close()
print("sağlık denetimi:", f"{hata} HATA" if hata else "geçti"); sys.exit(1 if hata else 0)
