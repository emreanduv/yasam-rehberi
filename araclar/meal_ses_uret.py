#!/usr/bin/env python3
"""Yaşam Rehberi sesli meal: sure meallerini yapımcının kendi ElevenLabs ses klonuyla okur.

Metin: www/data/core.json → texts.rowwad (Rowwad Tercüme Merkezi, QuranEnc), kelimesi kelimesine.
Okumada yalnız şunlar yapılır, kelime değişmez: dipnot işaretleri [1] okunmaz, "/" kısa duraksama olur.
Arapça tilavet yapılmaz; bu bir meal okumasıdır (uygulamada da öyle yazılır).

Çıktı: www/ses/meal/tr/<sure>.mp3 ve www/ses/meal/liste.json.
Anahtar yalnız ortam değişkeninden okunur (ELEVENLABS_API_KEY, GitHub Secrets). Hiçbir yere yazılmaz.

Ortam: SURELER="1,36,78-114"  ZORLA=1  MODEL=(boş: eleven_v4)  VOICE=(boş: "Emre Anduv")
       STABILITE=0.9  ETIKET="[Solemn, measured, reverent narration; deep, steady and serious]"
       KURU=1 (API'ye gitmez; yalnız okunacak metni ve kredi tahminini yazar)
"""
import json, os, re, subprocess, sys, tempfile, time, urllib.request, urllib.error

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = 'https://api.elevenlabs.io/v1'
CIKIS = os.path.join(KOK, 'www', 'ses', 'meal', 'tr')
LISTE = os.path.join(KOK, 'www', 'ses', 'meal', 'liste.json')
ETIKET = os.environ.get('ETIKET', '').strip() or '[Solemn, measured, reverent narration; deep, steady and serious]'
STABILITE = float(os.environ.get('STABILITE', '0.9') or 0.9)
PARCA = 2400  # bir istekte en çok karakter (ayet sınırında bölünür)
KURU = os.environ.get('KURU', '') == '1'


def sureler(ifade, en=114):
    out = []
    for p in (ifade or '').replace(' ', '').split(','):
        if not p:
            continue
        if '-' in p:
            a, b = p.split('-'); out += range(int(a), int(b) + 1)
        else:
            out.append(int(p))
    return [n for n in dict.fromkeys(out) if 1 <= n <= en]


def temizle(a):
    a = re.sub(r'\[\d+\]', '', a)
    a = a.replace('/', '... ')
    return re.sub(r'\s+', ' ', a).strip()


def metin_parcalari(veri, no):
    s = veri['surahs'][no - 1]
    bas = sum(x['count'] for x in veri['surahs'][:no - 1])
    ayetler = [temizle(a) for a in veri['texts']['rowwad'][bas:bas + s['count']]]
    giris = [f"{s['name']} Sûresi'nin meâli."]
    if no not in (1, 9):
        giris.append('Bismillâhirrahmânirrahîm.')
    parcalar, cur = [], []
    for c in giris + ayetler:
        if cur and len(' ... '.join(cur + [c])) > PARCA:
            parcalar.append(cur); cur = []
        cur.append(c)
    if cur:
        parcalar.append(cur)
    return [f"{ETIKET} " + ' ... '.join(p) for p in parcalar]


def istek(yol, anahtar, veri=None, ham=False):
    r = urllib.request.Request(API + yol, data=json.dumps(veri).encode() if veri is not None else None,
                               headers={'xi-api-key': anahtar, 'Content-Type': 'application/json',
                                        'Accept': 'audio/mpeg' if ham else 'application/json'})
    for deneme in range(4):
        try:
            with urllib.request.urlopen(r, timeout=300) as y:
                b = y.read()
                return b if ham else json.loads(b)
        except urllib.error.HTTPError as e:
            govde = e.read().decode('utf-8', 'replace')[:400]
            if e.code in (429, 500, 502, 503) and deneme < 3:
                time.sleep(8 * (deneme + 1)); continue
            raise RuntimeError(f'{e.code} {yol}: {govde}')


def ses_sec(anahtar):
    v = os.environ.get('VOICE', '').strip()
    if v:
        return v
    sesler = istek('/voices', anahtar).get('voices', [])
    adaylar = [x for x in sesler if (x.get('name') or '').strip().lower().startswith('emre anduv')]
    tr = [x for x in adaylar if 'tr' in json.dumps(x.get('labels') or {}).lower() + json.dumps(x.get('verified_languages') or []).lower()]
    sec = (tr or adaylar)
    if not sec:
        sys.exit('"Emre Anduv" adlı ses bulunamadı; VOICE girdisiyle ses kimliğini verin.')
    print('ses:', sec[0].get('name'), sec[0].get('voice_id'))
    return sec[0]['voice_id']


def main():
    veri = json.load(open(os.path.join(KOK, 'www', 'data', 'core.json'), encoding='utf-8'))
    liste = sureler(os.environ.get('SURELER', '1'))
    zorla = os.environ.get('ZORLA', '') == '1'
    os.makedirs(CIKIS, exist_ok=True)
    toplam = 0
    isler = []
    for no in liste:
        hedef = os.path.join(CIKIS, f'{no}.mp3')
        if os.path.exists(hedef) and not zorla:
            print(f'{no}: var, atlandı'); continue
        p = metin_parcalari(veri, no)
        toplam += sum(len(x) for x in p)
        isler.append((no, hedef, p))
    print(f'okunacak sure: {len(isler)}, yaklaşık kredi: {toplam}')
    if KURU:
        for no, _, p in isler[:3]:
            print(f'--- {no} ---'); [print(x[:400]) for x in p]
        return
    anahtar = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not anahtar:
        sys.exit('ELEVENLABS_API_KEY yok: GitHub → emreanduv/yasam-rehberi → Settings → Secrets and variables → Actions.')
    if not re.fullmatch(r'sk_[A-Za-z0-9_-]{20,}', anahtar):
        sys.exit(f'ELEVENLABS_API_KEY biçimi beklenmedik (uzunluk {len(anahtar)}, sk_ ile başlıyor: {anahtar.startswith("sk_")}, '
                 f'boşluk/satır sonu: {any(c.isspace() for c in anahtar)}). Anahtarı yeniden yapıştırın.')
    model = os.environ.get('MODEL', '').strip() or 'eleven_v4'
    ses = ses_sec(anahtar)
    for no, hedef, parcalar in isler:
        with tempfile.TemporaryDirectory() as td:
            dosyalar = []
            for i, metin in enumerate(parcalar):
                b = istek(f'/text-to-speech/{ses}?output_format=mp3_44100_128', anahtar, {
                    'text': metin, 'model_id': model,
                    'voice_settings': {'stability': STABILITE, 'similarity_boost': 0.75},
                }, ham=True)
                f = os.path.join(td, f'{i:03d}.mp3'); open(f, 'wb').write(b); dosyalar.append(f)
            ls = os.path.join(td, 'l.txt')
            open(ls, 'w').write(''.join(f"file '{f}'\n" for f in dosyalar))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', ls,
                            '-af', 'loudnorm=I=-16:TP=-1.5', '-ac', '1', '-ar', '44100', '-b:a', '64k', hedef], check=True)
        print(f'{no}: {veri["surahs"][no - 1]["name"]} hazır ({len(parcalar)} parça)')
    yaz_liste()


def yaz_liste():
    var = sorted(int(f[:-4]) for f in os.listdir(CIKIS) if f.endswith('.mp3') and f[:-4].isdigit())
    def sure_sn(no):
        o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                            os.path.join(CIKIS, f'{no}.mp3')], capture_output=True, text=True).stdout.strip()
        return round(float(o)) if o else 0
    json.dump({'tr': var, 'sure': {str(n): sure_sn(n) for n in var}, 'meal': 'rowwad', 'okuyan': 'Yapay zekâ ile seslendirilmiş meal (ElevenLabs); Kur\'an tilaveti değildir.'},
              open(LISTE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('liste:', var)


if __name__ == '__main__':
    if os.environ.get('YALNIZ_LISTE') == '1':
        yaz_liste()
    else:
        main()
