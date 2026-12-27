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
KABUK = """(() => { if (window.top !== window) return; const st = window.setTimeout; window.setTimeout = (f, t, ...a) => st(f, t === 15000 ? 60 : t, ...a);   // iki okuyuş arası 15 sn beklenmez
  const d = []; window.__degisti = () => d.forEach((f) => f({}));
  const dn = Date.now.bind(Date); Date.now = () => dn() + (window.__kay || 0);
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
        s.eski, s.tam, s.bulut, s.kv, s.bekleyen, s.prefs, s.cagri, s.cevrimici, s.kay = eski, tam, bulut, {}, {}, {}, [], True, 0; bulut.cihaz.append(s)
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
        """uygulamayı kapatıp bir gün sonra aç"""
        if s.pg: s.pg.close()
        if s.cevrimici: s.bulut.esitle()
        s.kay += 25 * 36e5; s.pg = s.ctx.new_page(); s.pg.add_init_script(f"window.__kay = {s.kay}"); s.pg.goto(URL + ("index.html" if s.tam else "cihaz.html")); s.pg.wait_for_timeout(bekle)
        if s.cevrimici: s.bulut.esitle()
    def gunler(s):
        """bulut kopyası kaldırılana kadar gereken açılışlar"""
        for _ in range(5): s.ac()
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
def girisler(v):
    """kayıttaki her girişin kısa listesi"""
    o = json.loads(v or "{}"); g = o.get("days", {}); r = [("tansiyon", x["id"]) for x in o.get("hlog", {}).get("bp", [])] + [("şeker", x["d"], x["v"]) for x in o.get("hlog", {}).get("glu", [])] + [("kilo", x["d"], x["kg"]) for x in o.get("weights", [])]
    for d in g: r += [("öğün", d, y, x["id"]) for y, l in g[d].get("meals", {}).items() for x in l] + [("hareket", d, x["id"], x["min"]) for x in g[d].get("ex", [])] + [("su", d, x["t"]) for x in g[d].get("wlog", [])]
    return sorted(r, key=str)
def sofra(ad, gunler, t, **k):
    """Sofra'nın gerçek kayıt biçimi; gunler: {gün: (öğün kimlikleri, [su anları], [yürüyüş dk])}"""
    d = {g: {"meals": {"b": [{"id": i, "name": i, "kcal": 100} for i in o], "l": [], "d": [], "s": []}, "water": 200 * len(su), "wlog": [{"t": x, "ml": 200} for x in su], "steps": 0, "ex": [{"id": "walk", "name": "Yürüyüş", "min": m, "kcal": m} for m in yur], "updatedAt": t} for g, (o, su, yur) in gunler.items()}
    return json.dumps({"lang": "tr", "mode": "free", "profile": ad and {"name": ad}, "days": d, "weights": [], "inbox": [], "plan": None, "hlog": {"bp": [], "glu": [], "sleep": [], "waist": []}, "updatedAt": t, **k}, ensure_ascii=False, separators=(",", ":"))   # tarayıcının yazdığıyla aynı biçim
def sar(v, t=5): return json.dumps({"t": t, "v": v}, ensure_ascii=False)
def kapat(*c):
    for x in c: x.ctx.close()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or ("/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None))
    # iki cihaz, iki sıra: eski bir cihaz buluta koymuş, öbürü güncellenmiş
    for sira in ("önce yeni", "önce eski"):
        g, e, y = dunya(b, (True, A), (False, A)); e.ac(); h(g.saglik(), f"[{sira}] eski sürüm sağlık kaydını buluta koyuyor (sınama anlamlı)")
        for c in ((y, e, y, e) if sira == "önce yeni" else (e, y, e, y)): c.ac()
        y.gunler(); e.ac()
        h(not g.saglik(), f"[{sira}] bulutta sağlık kaydı kalmadı"); h(e.oku() == A and y.oku() == A, f"[{sira}] iki cihazda da kayıt duruyor")
        e.yaz(YENI_A); e.don(); e.ac(); e.don(); y.don(); h(e.oku() == YENI_A and y.oku() == A, f"[{sira}] eski cihazda yeni giriş duruyor, güncel cihazınki değişmedi"); h(not g.saglik(), f"[{sira}] yeni giriş buluta çıkmadı"); kapat(e, y)
    # güncel cihaz tek başına: hiçbir şey çıkmaz
    g, y = dunya(b, (False, A)); y.ac(); y.yaz(YENI_A); y.don(); y.ac(); h(not g.saglik() and y.oku() == YENI_A, "[tek cihaz] kayıt buluta gitmiyor, yerinde"); kapat(y)
    # güncelleme: aynı telefon eskiden yüklemiş, sonra yeni giriş yapmış
    g, y = dunya(b, (True, A)); y.ac(); y.yaz(YENI_A); y.eski = False; y.gunler(); h(y.oku() == YENI_A and not y.oku("_sofra-buluttan"), "[güncelleme] kendi eski kopyası kaydı ezmedi, çoğaltılmadı"); h(not g.saglik(), "[güncelleme] bulut boş"); kapat(y)
    # yeniden kurulum: tek kopya bulutta; okunduğu açılışta kaldırılmaz (diske yazılmadan kapanabilir)
    g, e = dunya(b, (True, A)); e.ac(); e.sil_uygulama(); y = Cihaz(b, g, False); y.ac(); h(y.oku() == A, "[yeniden kurulum] kayıt geri geldi"); h(g.saglik(), "[yeniden kurulum] okunduğu açılışta bulut kopyası duruyor")
    y.don(); y.pg.reload(); y.don(); h(g.saglik(), "[yeniden kurulum] dönüş ve sayfa yenileme yeni açılış sayılmıyor")
    y.pg.evaluate("localStorage.removeItem('sofra.v1')"); y.ac(); h(y.oku() == A and g.saglik(), "[yarıda kapanma] diske yazılamamış kayıt buluttan yeniden alındı"); y.gunler(); h(y.oku() == A and not g.saglik(), "[yarıda kapanma] sonraki açılışta doğrulandı, bulut boşaldı"); kapat(y)
    g, e = dunya(b, (True, A)); e.ac(); e.sil_uygulama(); y = Cihaz(b, g, False); y.cevrimici = False; y.ac(); y.cevrimici = True; y.don(); h(y.oku() == A, "[yeniden kurulum] iCloud geç gelince de kayıt geri geldi"); y.gunler(); h(not g.saglik(), "[yeniden kurulum] sonra bulut boşaldı"); kapat(y)
    # iCloud'un bayat kopyası: kaybolan cihazın son yüklemesi, bayat kopyayı okuyan cihaz yüzünden silinmez
    ESKI_K, SON_K = sofra("Bir", {"2026-12-01": (["m1"], [], [])}, 10), sofra("Bir", {"2026-12-01": (["m1"], [], []), "2026-12-02": (["m2"], [], [])}, 20)
    g, y = dunya(b, (False,)); g.d["sofra.v1"] = sar(ESKI_K); g.esitle(); y.cevrimici = False; g.d["sofra.v1"] = sar(SON_K, 6); y.ac(); y.cevrimici = True; g.esitle(); y.ac(); y.ac()
    h(girisler(y.oku()) == girisler(SON_K), "[bayat iCloud] kaybolan cihazın son girişleri alındı"); y.gunler(); h(not g.saglik(), "[bayat iCloud] sonra bulut boşaldı"); kapat(y)
    # yeniden kurulup tek giriş yapılmış telefon: buluttaki geçmiş gizlenmez, sormadan birleşir
    GECMIS = sofra("Bir", {"2026-11-01": (["m1", "m2"], [1, 2], [30]), "2026-12-01": (["m3"], [3], [30, 30])}, 50, weights=[{"d": "2026-11-01", "kg": 80}], hlog={"bp": [{"id": "t1", "d": "2026-11-01", "s": 130, "di": 85}], "glu": [{"id": "s1", "d": "2026-11-01", "v": 98}]}, full=1)
    ERKEN = sofra(None, {"2026-12-01": (["m3", "m9"], [3, 9], [30])}, 90, weights=[{"d": "2026-12-01", "kg": 78}], hlog={"bp": [{"id": "t9", "d": "2026-12-01", "s": 120, "di": 80}], "glu": [{"id": "başka", "d": "2026-11-01", "v": 98}]})
    g, y = dunya(b, (False, ERKEN)); g.d["sofra.v1"] = sar(GECMIS); y.ac(); s = girisler(y.oku()); bek = [("tansiyon", "t1"), ("tansiyon", "t9"), ("şeker", "2026-11-01", 98), ("kilo", "2026-11-01", 80), ("kilo", "2026-12-01", 78)] + [("öğün", "2026-11-01", "b", "m1"), ("öğün", "2026-11-01", "b", "m2"), ("öğün", "2026-12-01", "b", "m3"), ("öğün", "2026-12-01", "b", "m9")] + [("su", "2026-11-01", 1), ("su", "2026-11-01", 2), ("su", "2026-12-01", 3), ("su", "2026-12-01", 9)] + [("hareket", "2026-11-01", "walk", 30)] + [("hareket", "2026-12-01", "walk", 30)] * 2
    h(s == sorted(bek, key=str), f"[birleştirme] her giriş bir kez duruyor, hiçbiri düşmedi {len(s)}/{len(bek)}"); o = json.loads(y.oku()); h((o["profile"] or {}).get("name") == "Bir" and o.get("full") == 1 and o["days"]["2026-12-01"]["water"] == 400, "[birleştirme] profil, Tam Sürüm ve su toplamı doğru")
    # sonradan silinen giriş geri getirilmez, bulut yine boşalır
    if "2026-11-01" in o["days"]: o["days"]["2026-11-01"]["meals"]["b"].pop(); o["updatedAt"] = 99
    v = json.dumps(o, ensure_ascii=False); y.yaz(v); y.gunler(); h(y.oku() == v and not g.saglik(), "[birleştirme] sonradan silinen öğün geri gelmedi, bulut boşaldı"); kapat(y)
    # seyrek açılan iPad: buluttaki yeni kayıt yine birleştirilir (öbür cihazda silinen giriş geri gelebilir, hiçbiri kaybolmaz)
    g, e, y = dunya(b, (True, GECMIS), (True,)); e.ac(); y.ac(); y.ac(); h(y.oku() == GECMIS, "[iPad] eski sürümde eşitlenmiş (sınama anlamlı)")
    YENI_K = sofra("Bir", {"2026-12-01": (["m3"], [3], []), "2026-12-09": (["m5"], [], [])}, 95, full=1); e.yaz(YENI_K); e.don(); e.don(); y.eski = False; y.ac(); h(set(girisler(y.oku())) == set(girisler(YENI_K)) | set(girisler(GECMIS)), "[iPad] buluttaki yeni kayıt geldi, cihazdaki hiçbir giriş düşmedi"); y.gunler(); h(not g.saglik(), "[iPad] sonra bulut boşaldı"); kapat(e, y)
    # aynı güne iki farklı tartı: yenisi geçerli, öbürü cihazda saklanır
    g, y = dunya(b, (False, sofra("Bir", {}, 9, weights=[{"d": "2026-12-01", "kg": 79}]))); g.d["sofra.v1"] = sar(sofra("Bir", {}, 5, weights=[{"d": "2026-12-01", "kg": 80}])); y.ac(); h(girisler(y.oku()) == [("kilo", "2026-12-01", 79)] and "80" in (y.oku("_sofra-buluttan") or ""), "[aynı gün iki tartı] yenisi geçerli, öbürü saklandı"); kapat(y)
    # Sofra yalnız açılmış (kayıt boş)
    g, e, y = dunya(b, (True, A), (False, '{"mode":"free","days":{},"weights":[]}')); e.ac(); y.ac(); h(y.oku() == A or girisler(y.oku()) == girisler(A), "[boş kayıt] buluttaki kayıt geldi"); kapat(e, y)
    # çevrimdışı kalmış eski cihaz sonradan yükler; güncel cihaz çevrimdışı açılır
    def ikisi(y): return {("tansiyon", "Birinci"), ("tansiyon", "İkinci")} <= set(girisler(y.oku()))
    g, e, y = dunya(b, (True, A), (False, B2)); e.cevrimici = False; e.ac(); y.ac(); e.cevrimici = True; e.don(); y.don(); y.gunler(); e.don(); h(not g.saglik() and e.oku() == A and ikisi(y), "[çevrimdışı eski cihaz] geç yükleme de alındı ve kaldırıldı"); kapat(e, y)
    g, e, y = dunya(b, (True, A), (False, B2)); e.ac(); y.cevrimici = False; y.ac(); y.cevrimici = True; y.don(); y.gunler(); e.don(); y.don(); h(not g.saglik() and e.oku() == A and ikisi(y), "[çevrimdışı güncel cihaz] sonra aldı ve kaldırdı"); kapat(e, y)
    # yer kalmadıysa bulut kopyasına dokunulmaz
    g, e, y = dunya(b, (True, A), (False, B2)); e.ac(); y.ctx.add_init_script("(() => { const s = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (/^(_sofra-buluttan|sofra.v1)$/.test(k)) throw new Error('dolu'); s.call(this, k, v); }; })()"); y.gunler(); h(g.saglik() and y.oku() == B2, "[yer yok] saklanamayan kopya bulutta bırakıldı"); kapat(e, y)
    # okunamayan bulut kopyası olduğu gibi saklanır
    g, y = dunya(b, (False, B2)); g.d["sofra.v1"] = sar('bozuk "kayıt'); y.gunler(); h(y.oku() == B2 and json.loads(y.oku("_sofra-buluttan") or "[]") == ['bozuk "kayıt'] and not g.saglik(), "[bozuk kopya] cihazda saklandı"); kapat(y)
    # boş işaretler: esitle.js v2 ile birbirini ezmez
    for im in ('{"t":"-","v":null,"haric":1}', '{"v":null}'):
        g, y = dunya(b, (False, A)); g.d["sofra.v1"] = im; y.ac(); y.don(); y.ac(); h(g.d["sofra.v1"] == im and "sofra.v1" not in y.bekleyen, f"[boş işaret] {im} yerinde bırakıldı"); kapat(y)
    # iki uygulama birden açık: öbürü (v2) kendi işaretini yazar, biz karşılık vermeyiz
    g, y = dunya(b, (False, A)); y.ac(); n0 = 0
    for _ in range(5):
        if g.d.get("sofra.v1") != '{"t":"-","v":null,"haric":1}': g.d["sofra.v1"] = '{"t":"-","v":null,"haric":1}'; n0 += 1
        y.don()
    h(n0 == 1, f"[iki uygulama açık] işaret yazma yarışı yok ({n0} yazış)"); kapat(y)
    # Sofra'nın kendi "kayıtlarını sil" düğmesi: silinen kayıt buluttan birleşip geri gelmez
    g, y = dunya(b, (False, B2, True)); g.d["sofra.v1"] = sar(A); y.cevrimici = False; y.ac(1500); y.pg.evaluate("() => new Promise((r) => { const f = document.createElement('iframe'); f.src = 'moduller/sofra.html'; f.onload = () => { f.contentWindow.eval('doReset()'); setTimeout(r, 500); }; document.body.append(f); })"); y.cevrimici = True; g.esitle(); y.ac(1500); y.ac(1500); h(girisler(y.oku()) == [], "[Sofra kayıtlarını sil] silinen kayıt geri gelmedi"); kapat(y)
    # widget (iOS): silmeden sonra izin dursa da yer yeniden kaydedilmez (Swift kaynağı; derlemesi saat-derleme.yml'de)
    k = open(KOK + "/ios/App/WatchWidget/Komplikasyon.swift", encoding="utf-8").read(); bol = lambda a, z: k[k.index(a):k.index(z, k.index(a))]
    al, canli = bol("func al() async", "CLLocationManager()"), bol("static func canliYer", "private static func kayitliAd")
    h("yerSilindi" in al and "yerSilindi" in canli[:canli.index("d.set(lat")] and "yerSilindi" in canli[canli.index("sehirAdi(l)"):canli.index("wIlce3")], "[widget] silinmişse konum alınmıyor ve yazılmıyor")

    # yalnız bu cihazda olan gün, bulut kopyasının kaldırılmasını engellemez; üç açılış ve 24 saat dolmadan kaldırılmaz
    IKI = sofra("Bir", {"2026-12-01": (["m1"], [], []), "2026-12-05": (["m7"], [7], [20])}, 30)
    for ad, saat, kalk in (("günde bir açılış", 25, True), ("bir saatte on açılış", .1, False), ("saat geri alınmış", -30, False)):
        g, y = dunya(b, (False, IKI)); g.d["sofra.v1"] = sar(ESKI_K); once = []
        for _ in range(8 if kalk else 10): y.kay += (saat - 25) * 36e5; y.ac(); once.append(g.saglik())
        h(once[:3] == [True] * 3 and once[-1] != kalk and girisler(y.oku()) == girisler(IKI), f"[bekleme] {ad}: ilk üç açılışta duruyor, sonunda {'kaldırıldı' if kalk else 'yine duruyor'}"); kapat(y)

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
