"""Saat Vitrini mağaza görselleri: python3 tools/magaza_saat.py [çıkış kökü]   (playwright ve Chrome/Chromium ister; TARAYICI ile yol verilebilir)
Ekranlar uygulamanın kendisinden, canlı veriyle çekilir; satıcı fotoğrafı yoktur, çizimler bizimdir.
Takip ekranındaki "düştü" yazıları gerçektir: "eklerken" fiyatı uygulamayla gelen eski veriden (www/data/vitrin.json), bugünkü fiyat canlı veriden gelir."""
import base64, functools, http.server, json, os, sys, threading, urllib.request
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright
KOK = Path(__file__).resolve().parent.parent; WWW = KOK / 'saat-vitrini/www'; CIK = Path(sys.argv[1]) if len(sys.argv) > 1 else KOK / 'store/saat-vitrini'
URL = 'https://raw.githubusercontent.com/emreanduv/yasam-rehberi/saat-veri/vitrin.json'
canli = json.loads(urllib.request.urlopen(URL, timeout=30).read()); eski = {u['id']: u for u in json.loads((WWW / 'data/vitrin.json').read_text())['items']}
an = int(datetime.fromisoformat(canli['checkedAt']).timestamp() * 1000) + 20 * 60000   # taramadan 20 dakika sonrası
# fiyatı gerçekten düşen üç ürün: ayrı markalardan, yüzde 3 ile 25 arası düşüş
dusen, marka = [], set()
for u in sorted(canli['items'], key=lambda u: u['id']):
    e = eski.get(u['id'])
    if e and u['marka'] not in marka and e['ad'] == u['ad'] and u.get('tur') == 'saat' and 0.75 <= u['fiyat'] / e['fiyat'] <= 0.97: dusen.append((u, e)); marka.add(u['marka'])
assert len(dusen) >= 3, 'fiyatı düşen üç ürün yok'
takip = {u['id']: {'fiyat': e['fiyat'], 't': an, 'ad': u['ad'], 'marka': u['marka'], 'tur': 'saat'} for u, e in dusen[:3]}
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
sv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(WWW))); threading.Thread(target=sv.serve_forever, daemon=True).start(); adres = f'http://127.0.0.1:{sv.server_port}/'
BOY = {'gorseller/iphone67': (430, 932, 3), 'play': (360, 640, 3)}   # 1290x2796 · 1080x1920
with sync_playwright() as p:
    b = p.chromium.launch(**({'executable_path': os.environ['TARAYICI']} if os.environ.get('TARAYICI') else {}))
    for yer, (w, h, k) in BOY.items():
        (CIK / yer).mkdir(parents=True, exist_ok=True)
        c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=k, locale='tr-TR', timezone_id='Europe/Istanbul')
        c.route('https://raw.githubusercontent.com/**', lambda r: r.fulfill(body=json.dumps(canli), content_type='application/json'))
        c.add_init_script(f"{{const O=Date;Date=class extends O{{constructor(...a){{a.length?super(...a):super({an})}}static now(){{return {an}}}}}}}")
        s = c.new_page(); hata = []; s.on('pageerror', lambda e: hata.append(str(e)))
        def ac(tk):
            s.goto(adres); s.evaluate("t=>{localStorage.setItem('sv.rehber',JSON.stringify({gor:{},kapali:true}));localStorage.setItem('takip',JSON.stringify(t));localStorage.setItem('haber',JSON.stringify(Object.fromEntries(Object.keys(t).map(k=>[k,1]))))}", tk); s.reload(); s.wait_for_selector('.kart'); s.evaluate('document.fonts.ready'); s.wait_for_timeout(500)
        def cek(ad): s.wait_for_timeout(450); s.screenshot(path=str(CIK / yer / f'{ad}.png'))
        ac({}); assert s.locator('#ekran img').count() == 0; cek('1-vitrin')
        s.click('[data-bolum=saat]'); s.locator('.kart').first.click(position={'x': 40, 'y': 60}); cek('2-detay'); s.keyboard.press('Escape')
        s.click('#filtreAc'); cek('3-filtre'); s.keyboard.press('Escape')
        s.click('[data-bolum=aksesuar]'); cek('4-aksesuar')
        ac(takip); s.click('#tabbar [data-s=takip]'); cek('5-takip'); assert s.locator('.dustu').count() == 3
        s.click('#tabbar [data-s=kose]'); cek('6-kose'); assert not hata, hata; c.close()
    # Google Play öne çıkan görseli
    v = lambda y, t: f'data:{t};base64,' + base64.b64encode(Path(y).read_bytes()).decode()
    s = b.new_page(viewport={'width': 1024, 'height': 500}); govde = f"""<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="css/fonts.css"><link rel="stylesheet" href="css/app.css"><style>html,body{{margin:0;width:1024px;height:500px;overflow:hidden;background:linear-gradient(160deg,#28555c,#0b1e22)}}
      .y{{position:absolute;left:0;top:0;width:290px;height:500px;object-fit:cover;object-position:50% 50%}} .m{{position:absolute;left:350px;top:130px;color:#fff;width:350px}} h1{{margin:0 0 14px;font:900 50px/1.1 'DM Sans',sans-serif}} p{{margin:0 0 44px;font:700 22px/1.4 'DM Sans',sans-serif;color:#cfe3df}} i{{font:400 34px Pacifico,cursive;color:#ffd23f}} .i{{font:700 18px 'DM Sans',sans-serif;white-space:nowrap}}
      .t{{position:absolute;right:26px;top:24px;width:254px;height:452px;border-radius:24px;border:5px solid #ffd23f;object-fit:cover;object-position:top}}</style>
      <img class="s" style="position:absolute;left:64px;top:128px;width:244px;height:244px;border-radius:48px" src="{v(KOK / 'store/saat-vitrini/play/simge-512.png', 'image/png')}"><div class="m"><h1>Saat Vitrini</h1><p>Saatçilerin ve markaların vitrini · fiyat takibi</p><span class="i">Bir <i>Mr. Anduv!</i> yapımıdır.</span></div><img class="t" src="{v(CIK / 'play/1-vitrin.png', 'image/png')}">"""
    s.route(adres + 'one-cikan', lambda r: r.fulfill(body=govde, content_type='text/html')); s.goto(adres + 'one-cikan')
    s.evaluate('document.fonts.ready'); assert s.evaluate("[...document.fonts].some(f=>f.family.includes('Pacifico')&&f.status=='loaded')"), 'yazı tipi yüklenmedi'; s.wait_for_timeout(300); s.screenshot(path=str(CIK / 'play/one-cikan-1024x500.png')); b.close()
print('takip:', [(u['marka'], u['ad'][:40], e['fiyat'], '→', u['fiyat']) for u, e in dusen[:3]], '| veri', canli['checkedAt'])
