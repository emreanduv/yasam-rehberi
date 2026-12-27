"""Saat Vitrini mağaza görselleri: python3 tools/magaza_saat.py [çıkış kökü]   (playwright ve Chrome/Chromium ister; TARAYICI ile yol verilebilir)
Ekranlar uygulamanın kendisinden çekilir. Mağaza karesinde gerçek marka ve satıcı adı görünmez: canlı taramanın saat fiyatları ve ürün türleri kalır,
marka, satıcı ve ürün adları burada örnek adlarla değişir (ornekle). Uygulama ve gerçek verisi değişmez. Her karede gerçek ad araması yapılır, bulunursa durur."""
import base64, functools, http.server, json, os, re, sys, threading, urllib.request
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
# ── örnek adlar
GERCEK = {a for u in [*canli['items'], *eski.values()] for a in (u['marka'], u['satici'])} | {'Rolex', 'Patek', 'Breguet', 'Omega', 'Cartier', 'Audemars', 'Jacob & Co', "Sotheby's", "Christie's", 'Phillips'}
kucuk = lambda t: t.replace('İ', 'i').replace('I', 'ı').lower()
ARA = re.compile(r'(?<!\w)(' + '|'.join(sorted((re.escape(kucuk(a)) for a in GERCEK), key=len, reverse=True)) + r')(?!\w)')
MARKA = {m: f'Örnek Marka {"ABCDEFGHIJKL"[i % 12]}' for i, m in enumerate(sorted({u['marka'] for u in canli['items']}))}
SATICI = {m: f'Örnek Satıcı {i % 9 + 1}' for i, m in enumerate(sorted({u['satici'] for u in canli['items']}))}
TUR_AD = [('cep saat', ['Köstekli cep saati']), ('köstek', ['Köstekli cep saati']), ('masa saat', ['Ahşap masa saati']), ('duvar saat', ['Ahşap masa saati']), ('gözlü', ['Güneş gözlüğü']), ('yüzü', ['Gümüş yüzük', 'Taşlı yüzük']), ('bileklik', ['Gümüş bileklik', 'Deri bileklik']), ('künye', ['Çelik künye']), ('tesbih', ['Doğal taş tespih']), ('tespih', ['Doğal taş tespih']), ('kol düğme', ['Kol düğmesi']), ('kalem', ['Tükenmez kalem']), ('kılıf', ['Deri kılıf']), ('çakmak', ['Metal çakmak'])]
SAAT_AD = ['Çelik kordonlu kol saati', 'Deri kordonlu kol saati', 'Klasik kol saati', 'Spor kol saati', 'Takvimli kol saati', 'Hasır kordonlu kol saati']
# aksesuarda gerçek fiyat örnek adla birlikte inandırıcı durmuyor (altın bir ürünün fiyatı "Deri bileklik"te görünüyordu): türüne göre aralık
FIYAT = {'Güneş gözlüğü': (1200, 4500), 'Gümüş yüzük': (900, 3200), 'Taşlı yüzük': (1200, 4800), 'Gümüş bileklik': (1100, 3900), 'Deri bileklik': (450, 1400), 'Çelik künye': (500, 1500), 'Doğal taş tespih': (600, 2800),
         'Köstekli cep saati': (1400, 5200), 'Ahşap masa saati': (900, 3600), 'Kol düğmesi': (700, 2600), 'Tükenmez kalem': (600, 2400), 'Deri kılıf': (400, 1300), 'Metal çakmak': (900, 3200), 'Hediyelik aksesuar': (300, 1200)}
# mağaza karesindeki ürün görseli: kendi 3B modellerimiz (tools/urun_modelleri.py); uygulamanın içindeki çizimler değişmez
URUN = KOK / 'store/saat-vitrini/urunler'
GORSEL = {**dict(zip(SAAT_AD, ['saat-celik', 'saat-deri', 'saat-klasik', 'saat-spor', 'saat-takvim', 'saat-hasir'])), 'Kol saati': 'saat-celik', 'Akıllı saat': 'akilli', "GPS'li akıllı saat": 'akilli', 'Güneş gözlüğü': 'gozluk', 'Gümüş yüzük': 'yuzuk', 'Taşlı yüzük': 'yuzuk-tasli',
          'Gümüş bileklik': 'bileklik-gumus', 'Deri bileklik': 'bileklik-deri', 'Çelik künye': 'kunye', 'Doğal taş tespih': 'tespih', 'Kol düğmesi': 'kol-dugmesi', 'Tükenmez kalem': 'kalem', 'Deri kılıf': 'kilif', 'Metal çakmak': 'cakmak', 'Köstekli cep saati': 'cep-saati', 'Ahşap masa saati': 'masa-saati', 'Hediyelik aksesuar': 'hediye'}
UYG = (WWW / 'js/app.js').read_text(); SIMGE = 'function simge(u){'; assert UYG.count(SIMGE) == 1, 'uygulamada simge() değişmiş'
UYG = UYG.replace(SIMGE, SIMGE + f'{{const g={json.dumps(GORSEL, ensure_ascii=False)}[u.ad];if(!g)throw new Error("görseli yok: "+u.ad);return `<img class="simge" src="urunler/${{g}}.webp" alt="">`;}}')
def ornekle(u):
    n, t, h = kucuk(u['ad']), u.get('tur'), int(u['id'][:6], 16)
    if t in ('aksesuar', 'kulup') or 'gözlü' in n: adlar = next((a for k, a in TUR_AD if k in n), ['Metal çakmak'] if u['marka'] == 'Zippo' else ['Kol saati'] if 'saat' in n else ['Hediyelik aksesuar'])
    else: adlar = ['Akıllı saat', 'GPS\'li akıllı saat'] if t == 'akilli' else SAAT_AD
    ad = adlar[h % len(adlar)]; fiyat = {}
    if ad in FIYAT:
        az, cok = FIYAT[ad]; y = round((az + h % (cok - az)) / 50) * 50 - 1; fiyat = {'fiyat': y}
        if u.get('eski') and u.get('indirim'): fiyat['eski'] = round(y / (1 - u['indirim'] / 100) / 10) * 10 - 1
    return {**u, **fiyat, 'marka': MARKA[u['marka']], 'satici': SATICI[u['satici']], 'ad': ad, 'model': '', 'ozellik': [], 'site': 'örnek mağaza', 'url': 'https://example.com/'}
canli = {**canli, 'items': [ornekle(u) for u in canli['items']], **{k: [] for k in ('markalar', 'aksesuar', 'akilli', 'kulup') if k in canli}}
yeni = {u['id']: u for u in canli['items']}; takip = {i: {**t, 'ad': yeni[i]['ad'], 'marka': yeni[i]['marka']} for i, t in takip.items()}
kose = json.loads((WWW / 'data/kose.json').read_text())   # Köşe'de uygulamanın gerçek kartlarından marka adı geçmeyenler
KART = ['Takiyüddin er-Râsıd', 'Ahmed Eflâkî Dede', 'İzmir Saat Kulesi', 'Topkapı Sarayı · Saat Koleksiyonu']
kose = {'koleksiyon': sorted((k for k in kose['koleksiyon'] if k['ad'] in KART), key=lambda k: KART.index(k['ad'])), 'ustalar': [], 'renk': {f'Örnek Marka {h}': r for h, r in zip('ABCDEFGHIJKL', ['#28555c', '#b4451f', '#2b4c7e', '#7a1f46', '#3f6b3a', '#5a4a8a', '#8a6a24', '#1f6f78', '#4a4f57', '#a33b3b', '#34608f', '#6b4a35'])}}
assert len(kose['koleksiyon']) == len(KART)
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
        c.route('**/data/kose.json', lambda r: r.fulfill(body=json.dumps(kose), content_type='application/json')); c.route('**/data/vitrin.json', lambda r: r.fulfill(body=json.dumps(canli), content_type='application/json'))
        c.route('**/js/app.js*', lambda r: r.fulfill(body=UYG, content_type='text/javascript')); c.route('**/urunler/*.webp', lambda r: r.fulfill(body=(URUN / r.request.url.rsplit('/', 1)[1]).read_bytes(), content_type='image/webp'))
        c.add_init_script(f"{{const O=Date;Date=class extends O{{constructor(...a){{a.length?super(...a):super({an})}}static now(){{return {an}}}}}}}")
        # telefondaki uygulama gibi: bildirim eklentisi var, ekrandaki yazılar da telefondakiler
        c.add_init_script("window.Capacitor={isNativePlatform:()=>true,getPlatform:()=>'ios',Plugins:{LocalNotifications:new Proxy({},{get:(_, a)=>a==='then'?undefined:async()=>({display:'granted',notifications:[]})})}}")
        s = c.new_page(); hata = []; s.on('pageerror', lambda e: hata.append(str(e)))
        def ac(tk):
            s.goto(adres); s.evaluate("t=>{localStorage.setItem('mranduv.dil','tr');localStorage.setItem('mranduv.gorunum','aydinlik');localStorage.setItem('sv.rehber',JSON.stringify({gor:{},kapali:true}));localStorage.setItem('takip',JSON.stringify(t));localStorage.setItem('haber',JSON.stringify(Object.fromEntries(Object.keys(t).map(k=>[k,1]))))}", tk); s.reload(); s.wait_for_selector('.kart'); s.evaluate('document.fonts.ready'); s.wait_for_timeout(500)
        def cek(ad):
            s.wait_for_function("[...document.querySelectorAll('img.simge')].filter(i=>i.getBoundingClientRect().top<innerHeight).every(i=>i.complete&&i.naturalWidth)")
            s.wait_for_timeout(450); kacak = set(ARA.findall(kucuk(s.evaluate("document.body.innerText")))); assert not kacak, f'{ad}: gerçek ad görünüyor {kacak}'
            s.screenshot(path=str(CIK / yer / f'{ad}.png'))
        ac({}); assert s.locator('#ekran svg.simge').count() == 0 and s.locator('#ekran img:not(.simge)').count() == 0; cek('1-vitrin')
        s.click('[data-bolum=saat]'); s.locator('.kart').first.click(position={'x': 40, 'y': 60}); cek('2-detay'); s.keyboard.press('Escape')
        s.click('#filtreAc'); cek('3-filtre'); s.keyboard.press('Escape')
        s.click('[data-bolum=aksesuar]'); cek('4-aksesuar')
        ac(takip); s.click('#tabbar [data-s=takip]'); cek('5-takip'); assert s.locator('.dustu').count() == 3 and 'bildirim gönderir' in s.inner_text('#ekran'), 'takip karesi telefondaki yazıyı göstermiyor'
        s.click('#tabbar [data-s=kose]'); cek('6-kose'); assert not hata, hata; c.close()
    # Google Play öne çıkan görseli
    v = lambda y, t: f'data:{t};base64,' + base64.b64encode(Path(y).read_bytes()).decode()
    s = b.new_page(viewport={'width': 1024, 'height': 500}); govde = f"""<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="css/fonts.css"><link rel="stylesheet" href="css/app.css"><style>html,body{{margin:0;width:1024px;height:500px;overflow:hidden;background:linear-gradient(160deg,#28555c,#0b1e22)}}
      .y{{position:absolute;left:0;top:0;width:290px;height:500px;object-fit:cover;object-position:50% 50%}} .m{{position:absolute;left:350px;top:130px;color:#fff;width:350px}} h1{{margin:0 0 14px;font:900 50px/1.1 'DM Sans',sans-serif}} p{{margin:0 0 44px;font:700 22px/1.4 'DM Sans',sans-serif;color:#cfe3df}} i{{font:400 34px Pacifico,cursive;color:#ffd23f}} .i{{font:700 18px 'DM Sans',sans-serif;white-space:nowrap}}
      .t{{position:absolute;right:26px;top:24px;width:254px;height:452px;border-radius:24px;border:5px solid #ffd23f;object-fit:cover;object-position:top}}</style>
      <img class="s" style="position:absolute;left:64px;top:128px;width:244px;height:244px;border-radius:48px" src="{v(KOK / 'store/saat-vitrini/play/simge-512.png', 'image/png')}"><div class="m"><h1>Saat Vitrini</h1><p>Saatçilerin ve markaların vitrini · fiyat takibi</p><span class="i">Bir <i>Mr. Anduv!</i> yapımıdır.</span></div><img class="t" src="{v(CIK / 'play/1-vitrin.png', 'image/png')}">"""
    s.route(adres + 'one-cikan', lambda r: r.fulfill(body=govde, content_type='text/html')); s.goto(adres + 'one-cikan')
    s.evaluate('document.fonts.ready'); assert s.evaluate("[...document.fonts].some(f=>f.family.includes('Pacifico')&&f.status=='loaded')"), 'yazı tipi yüklenmedi'; s.wait_for_timeout(300); s.screenshot(path=str(CIK / 'play/one-cikan-1024x500.png')); b.close()
print('takip:', list(takip.values()), '| veri', canli['checkedAt'], '| aranan gerçek ad', len(GERCEK))
