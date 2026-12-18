#!/usr/bin/env python3
"""Haftalık Cuma (ve bayram) hutbesi bilgisi: Diyanet İşleri Başkanlığı'nın herkese açık hutbe listesinden.

Kaynak: e-Devlet "Diyanet İşleri Cuma ve Bayram Hutbeleri" listesi (tarih, başlık, sesli hutbe bağlantısı)
ve dinhizmetleri.diyanet.gov.tr'deki resmî PDF. Hiçbir metin değiştirilmez, özetlenmez, yorumlanmaz.

Uygulamaya giden: başlık, tarih, resmî PDF ve ses bağlantısı, hutbenin ilk paragrafından en çok ~240
karakterlik, cümle sınırında biten kısa bir alıntı (FSEK m.35, kaynak gösterilerek). Tam metin ve ses
uygulamaya konmaz; kullanıcı resmî bağlantıdan okur/dinler (Diyanet'ten yazılı izin gelene kadar).
"Diyanet" adı yalnız kaynak olarak anılır (633 sayılı Kanun ek md.).

Çıktı: www/hutbe/son.json   Ortam: KURU=1 (dosyaya yazmaz, ekrana basar)
"""
import html, json, os, re, subprocess, sys, tempfile, unicodedata, urllib.parse, urllib.request, datetime

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKIS = os.path.join(KOK, 'www', 'hutbe', 'son.json')
LISTE = 'https://www.turkiye.gov.tr/diyanet-isleri-cuma-ve-bayram-hutbeleri'
SAYFA = 'https://dinhizmetleri.diyanet.gov.tr/kategoriler/yayinlarimiz/hutbeler/t%C3%BCrk%C3%A7e'
DH = 'https://dinhizmetleri.diyanet.gov.tr/Documents/'
UA = {'User-Agent': 'Mozilla/5.0 (Yasam Rehberi hutbe bilgisi; github.com/emreanduv/yasam-rehberi)'}


def al(url, bayt=False, ust=None, deneme=3):
    import time
    for i in range(deneme):
        try:
            r = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(r, timeout=40) as y:
                b = y.read(ust) if ust else y.read()
                return (b, y.headers.get('Content-Type', '')) if bayt else b.decode('utf-8', 'replace')
        except Exception:
            if i == deneme - 1:
                raise
            time.sleep(5 * (i + 1))


def liste():
    s = al(LISTE)
    out = []
    for satir in re.findall(r'<tr[^>]*>(.*?)</tr>', s, re.S):
        h = [html.unescape(re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', satir, re.S)]
        if len(h) < 2 or not re.fullmatch(r'\d{2}\.\d{2}\.\d{4}', h[0]):
            continue
        g, a, y = h[0].split('.')
        ses = next((l for l in re.findall(r'href="([^"]+)"', satir) if l.lower().endswith('.mp3')), '')
        if ses.startswith('http://'):
            ses = 'https://' + ses[7:]
        out.append({'tarih': f'{y}-{a}-{g}', 'baslik': h[1], 'ses': ses})
    return out


def pdf_bul(baslik):
    """Resmî PDF: dinhizmetleri/Documents/<başlık>.pdf (NFC ya da NFD yazımı)."""
    for bicim in ('NFC', 'NFD'):
        url = DH + urllib.parse.quote(unicodedata.normalize(bicim, baslik) + '.pdf')
        try:
            b, tur = al(url, bayt=True, ust=5)
            if b.startswith(b'%PDF') or 'pdf' in tur:
                return url
        except Exception:
            pass
    return ''


SELAM = re.compile(r'^(Muhterem|Aziz|Kıymetli|Değerli|Saygıdeğer|Sevgili)\b.*!\s*$')


def alinti(pdf_url):
    """Hutbenin selamdan sonraki ilk paragrafından cümle sınırında biten kısa alıntı; değiştirilmeden."""
    if not pdf_url:
        return ''
    b, _ = al(pdf_url, bayt=True)
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(b); f.flush()
        t = subprocess.run(['pdftotext', f.name, '-'], capture_output=True, text=True).stdout
    satirlar = [s.strip() for s in t.splitlines()]
    try:
        i = next(k for k, s in enumerate(satirlar) if SELAM.match(s))
    except StopIteration:
        return ''
    par = []
    for s in satirlar[i + 1:]:
        if not s or SELAM.match(s):
            break
        par.append(s)
    metin = re.sub(r'\s+', ' ', ' '.join(par)).strip()
    metin = re.sub(r'(?<=[a-zçğıöşüâîû])\d+(?=[\s.,;:”"])', '', metin)  # dipnot numaraları
    cumleler = re.findall(r'[^.!?]+[.!?]', metin)
    out = ''
    for c in cumleler:
        if len(out) + len(c) > 240 and out:
            break
        out += c
    return out.strip() if len(out.strip()) >= 40 else ''


def main():
    try:
        hl = liste()
    except Exception as e:
        # e-Devlet yurt dışı (ör. GitHub koşucusu) bağlantılarını kesebilir. Eldeki dosya kalır;
        # uygulama yalnız "bu haftanın" hutbesini bildirdiği için eski veri yanlış bildirim üretmez.
        print(f'::warning::Hutbe listesine ulaşılamadı ({type(e).__name__}); eldeki son.json korunuyor.')
        return
    if not hl:
        sys.exit('Hutbe listesi okunamadı (sayfa yapısı değişmiş olabilir).')
    son = hl[0]
    son['pdf'] = pdf_bul(son['baslik'])
    son['alinti'] = alinti(son['pdf'])
    veri = {
        'son': son,
        'onceki': [{'tarih': h['tarih'], 'baslik': h['baslik'], 'ses': h['ses']} for h in hl[1:8]],
        'kaynak': 'Diyanet İşleri Başkanlığı',
        'kaynakSayfa': SAYFA,
        'not': 'Başlık ve kısa alıntı değiştirilmeden, kaynak gösterilerek; tam metin ve ses resmî bağlantıda.',
        'alindi': datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    if os.environ.get('KURU') == '1':
        print(json.dumps(veri, ensure_ascii=False, indent=1)); return
    os.makedirs(os.path.dirname(CIKIS), exist_ok=True)
    eski = json.load(open(CIKIS, encoding='utf-8')) if os.path.exists(CIKIS) else {}
    if eski.get('son', {}).get('tarih') == son['tarih'] and eski.get('son', {}).get('baslik') == son['baslik'] and eski.get('son', {}).get('alinti') == son['alinti']:
        print('değişiklik yok:', son['tarih'], son['baslik']); return
    json.dump(veri, open(CIKIS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('yazıldı:', son['tarih'], son['baslik'], '| pdf:', bool(son['pdf']), '| alıntı:', len(son['alinti']))


if __name__ == '__main__':
    main()
