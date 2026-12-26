"""Tam yazılan ad önce gelmeli: "Van" Vancouver'a, "Muş" Muscat'a, "Of" Offenbach'a yenilmemeli. Enter ilk öneriyi ekler, yanlışsa pasaporta yanlış ülke basılır."""
import sys, os, subprocess, time
from playwright.sync_api import sync_playwright
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8793', '--directory', KOK + '/www'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
# yazılan → beklenen ülke, beklenen kayıt adı (None: ada bakılmaz)
DENE = [('Van', 'TR', 'Van'), ('VAN', 'TR', 'Van'), ('Muş', 'TR', 'Muş'), ('MUŞ', 'TR', 'Muş'), ('Of', 'TR', 'Of'), ('of', 'TR', 'Of'),
        ('Paris', 'FR', None), ('Roma', 'IT', None), ('Vancouver', 'CA', None), ('vanco', 'CA', None), ('Muscat', 'OM', None), ('istan', 'TR', None),
        ('Sinop', {'tr': 'TR', 'en': 'BR'}, 'Sinop'), ('Kazan', 'RU', None), ('Çin', 'CN', None), ('Küba', 'CU', None), ('Fas', 'MA', None), ('Mali', 'GN', None)]   # tam ülke adı benzeyen şehirden önce; aynı adlı şehir varsa (Mali, Gine) ekranın konusu şehir
hata = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(**({'executable_path': os.environ['TARAYICI']} if os.environ.get('TARAYICI') else {}))
        for dil in ('tr', 'en'):
            for q, ulke, ad in DENE:
                ulke = ulke[dil] if isinstance(ulke, dict) else ulke
                s = b.new_context(viewport={'width': 390, 'height': 844}).new_page(); s.on('pageerror', lambda e: hata.append(str(e)))
                s.add_init_script(f"try{{localStorage.setItem('gp.dil','{dil}');localStorage.setItem('gp.rehber',JSON.stringify({{kapali:true}}))}}catch(e){{}}")
                s.goto('http://localhost:8793/index.html'); s.click('[data-sehirler]'); s.fill('#dSehir', q); s.press('#dSehir', 'Enter'); s.wait_for_timeout(150)
                v = {k: x.get('s') for k, x in s.evaluate('JSON.parse(localStorage.getItem("gp.veri")||"{}").ulkeler||{}').items()}
                tamam = list(v) == [ulke] and (ad is None or v[ulke] == [ad]); print('✔' if tamam else '✘', dil, q, '→', v)
                if not tamam: hata.append(f'{dil} {q}: {v}')
                s.context.close()
        b.close()
finally: srv.terminate()
if hata: print('HATA', hata); sys.exit(1)
print('tamam')
