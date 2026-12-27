"""Tam yazılan ad önce gelmeli: "Van" Vancouver'a, "Muş" Muscat'a, "Of" Offenbach'a yenilmemeli. Enter ilk öneriyi ekler, yanlışsa pasaporta yanlış ülke basılır. Bütün ülkeler (TR, EN) ve 81 il denenir."""
import sys, os, subprocess, time
from playwright.sync_api import sync_playwright
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8793', '--directory', KOK + '/www'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
# yazılan → beklenen ülke, beklenen kayıt adı (None: ada bakılmaz)
DENE = [('Van', 'TR', 'Van'), ('VAN', 'TR', 'Van'), ('Muş', 'TR', 'Muş'), ('MUŞ', 'TR', 'Muş'), ('Of', 'TR', 'Of'), ('of', 'TR', 'Of'),
        ('Paris', 'FR', None), ('Roma', 'IT', None), ('Vancouver', 'CA', None), ('vanco', 'CA', None), ('Muscat', 'OM', None), ('istan', 'TR', None),
        ('Sinop', {'tr': 'TR', 'en': 'BR'}, 'Sinop'), ('Kazan', 'RU', None), ('Çin', 'CN', None), ('Küba', 'CU', None), ('Fas', 'MA', None), ('Mali', 'ML', None), ('Peru', 'PE', None), ('Greece', 'GR', None), ('China', 'CN', None), ('KKTC', 'XN', None),
        ('Hatay', 'TR', 'Antakya'), ('Kocaeli', 'TR', 'İzmit'), ('Sakarya', 'TR', 'Adapazarı'), ('Maraş', 'TR', 'Kahramanmaraş'), ('GIESSEN', 'DE', None)]
YOK = ['ovosibirs', 'qwxz']   # adı yalnız içinde geçen ya da hiç olmayan: Enter bir şey eklemez
IL = 'Adana Adıyaman Afyonkarahisar Ağrı Aksaray Amasya Ankara Antalya Ardahan Artvin Aydın Balıkesir Bartın Batman Bayburt Bilecik Bingöl Bitlis Bolu Burdur Bursa Çanakkale Çankırı Çorum Denizli Diyarbakır Düzce Edirne Elazığ Erzincan Erzurum Eskişehir Gaziantep Giresun Gümüşhane Hakkâri Hatay Iğdır Isparta İstanbul İzmir Kahramanmaraş Karabük Karaman Kars Kastamonu Kayseri Kilis Kırıkkale Kırklareli Kırşehir Kocaeli Konya Kütahya Malatya Manisa Mardin Mersin Muğla Muş Nevşehir Niğde Ordu Osmaniye Rize Sakarya Samsun Şanlıurfa Siirt Sinop Şırnak Sivas Tekirdağ Tokat Trabzon Tunceli Uşak Van Yalova Yozgat Zonguldak'.split()
assert len(IL) == 81
# ekrana yazıp Enter'a basar, hangi önerinin seçildiğini kaydeder (pasaporta yazmadan)
TOPLU = '''(L) => { const inp = document.querySelector('#dSehir'), on = document.querySelector('#dOneri'); let sec = null;
  const dur = (e) => { const b = e.target.closest('button'); sec = b.dataset.dUlke || b.dataset.dEkle; e.stopImmediatePropagation(); }; document.addEventListener('click', dur, true);
  const cik = L.map((q) => { sec = null; inp.value = q; inp.dispatchEvent(new Event('input')); inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' })); return sec; }); document.removeEventListener('click', dur, true); return cik; }'''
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
            s = b.new_context(viewport={'width': 390, 'height': 844}).new_page(); s.on('pageerror', lambda e: hata.append(str(e)))
            s.add_init_script(f"try{{localStorage.setItem('gp.dil','{dil}');localStorage.setItem('gp.rehber',JSON.stringify({{kapali:true}}))}}catch(e){{}}")
            s.goto('http://localhost:8793/index.html'); s.click('[data-sehirler]')
            U = s.evaluate("ULKELER.map((u) => [u.k, u.a, u.en, u.a.toLocaleUpperCase('tr-TR')])")
            grup = {'ülke': [(ad, u[0]) for u in U for ad in u[1:]], 'il': [(x, 'TR') for i in IL if not (dil == 'en' and i == 'Sinop') for x in (i, i.replace('i', 'İ').upper())], 'yok': [(x, None) for x in YOK]}
            for g, L in grup.items():
                k = [(q, b2, c) for (q, b2), c in zip(L, s.evaluate(TOPLU, [q for q, _ in L])) if (c or '').split('|')[0] != (b2 or '')]
                print('✔' if not k else '✘', dil, g, len(L), 'ad', k[:12])
                if k: hata.append(f'{dil} {g}: {len(k)} yanlış {k[:40]}')
            s.context.close()
        b.close()
finally: srv.terminate()
if hata: print('HATA', hata); sys.exit(1)
print('tamam')
