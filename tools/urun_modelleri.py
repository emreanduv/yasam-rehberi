"""Saat Vitrini mağaza karelerindeki örnek ürünler: kendi 3B modellerimiz, hiçbir markanın ürününe benzetilmedi, üstlerinde yazı ve logo yok.
  blender -b --factory-startup -P tools/urun_modelleri.py -- <çıktı klasörü> [ad ...]     (saydam zeminli 720 px PNG)"""
import bpy, math, sys, os
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; CIK = os.path.abspath(A[0]); SEC = A[1:]
R = math.radians; os.makedirs(CIK, exist_ok=True)

def mal(ad, renk, metal=0., puruz=.4, kabart=0., olcek=40., dalga=False, cam=0., kat=0.):
    m = bpy.data.materials.new(ad); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*renk, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = puruz
    b.inputs['Transmission Weight'].default_value = cam; b.inputs['Coat Weight'].default_value = kat; b.inputs['Coat Roughness'].default_value = .08
    if kabart:
        t = n.new('ShaderNodeTexWave' if dalga else 'ShaderNodeTexVoronoi'); k = n.new('ShaderNodeTexCoord'); u = n.new('ShaderNodeBump')
        t.inputs['Scale'].default_value = olcek; l.new(k.outputs['Object'], t.inputs['Vector']); u.inputs['Strength'].default_value = kabart; u.inputs['Distance'].default_value = .03
        l.new(t.outputs['Color' if dalga else 'Distance'], u.inputs['Height']); l.new(u.outputs['Normal'], b.inputs['Normal'])
    return m

def ekle(ad, v, f, m, pah=0., yumusak=True):
    d = bpy.data.meshes.new(ad); d.from_pydata(v, [], f); d.update(); o = bpy.data.objects.new(ad, d); bpy.context.collection.objects.link(o); d.materials.append(m)
    if yumusak: d.shade_smooth()
    if pah: b = o.modifiers.new('p', 'BEVEL'); b.width = pah; b.segments = 3; b.limit_method = 'ANGLE'
    if yumusak: o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o

def torna(ad, profil, m, x=0, y=0, z=0, n=128, pah=0.):   # profil: (yarıçap, yükseklik)
    v = [(r * math.cos(2 * math.pi * i / n) + x, r * math.sin(2 * math.pi * i / n) + y, h + z) for r, h in profil for i in range(n)]; k = len(profil)
    f = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(k - 1) for i in range(n)]
    o = ekle(ad, v, f, m, pah); e = o.modifiers.new('k', 'EDGE_SPLIT'); e.split_angle = R(32); return o

def kutu(ad, b, yer, m, pah=.03, don=(0, 0, 0)):
    x, y, z = (i / 2 for i in b); v = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    o = ekle(ad, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, pah); o.location = yer; o.rotation_euler = don; return o

def boru(ad, noktalar, r, m, kapali=False):
    c = bpy.data.curves.new(ad, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(noktalar) - 1); s.use_cyclic_u = kapali; s.use_smooth = True
    for p, q in zip(s.points, noktalar): p.co = (*q, 1)
    o = bpy.data.objects.new(ad, c); bpy.context.collection.objects.link(o); c.materials.append(m); return o

def silindir(ad, r, h, yer, m, don=(0, 0, 0), pah=.03):
    o = torna(ad, [(0, 0), (r - pah, 0), (r, pah), (r, h - pah), (r - pah, h), (0, h)], m, n=64); o.location = yer; o.rotation_euler = don; return o

def kure(ad, r, yer, m, yassi=1.):
    n = 16; o = torna(ad, [(r * math.sin(math.pi * i / n), -r * yassi * math.cos(math.pi * i / n)) for i in range(n + 1)], m, n=32); o.location = yer; return o

CELIK = lambda: mal('celik', (.62, .64, .67), 1, .22)
KOYU = lambda: mal('koyu celik', (.10, .105, .115), 1, .3)
ALTIN = lambda: mal('altin', (.83, .55, .22), 1, .2)
z_kayis = lambda y: -.030 * max(0, abs(y) - 1.6) ** 2   # kayış uçlara doğru aşağı kıvrılır

def serit(ad, en0, en1, kal, y0, y1, m, pah):   # kayışın bir yarısı
    n = 40; v = []; f = []
    for i in range(n + 1):
        t = i / n; y = y0 + (y1 - y0) * t; e = (en0 + (en1 - en0) * t) / 2; z = z_kayis(y)
        v += [(-e, y, z - kal), (e, y, z - kal), (e, y, z), (e * .6, y, z + kal * .35), (-e * .6, y, z + kal * .35), (-e, y, z)]
    for i in range(n):
        for a in range(6): f.append((i * 6 + a, i * 6 + (a + 1) % 6, i * 6 + 6 + (a + 1) % 6, i * 6 + 6 + a))
    f += [tuple(range(6)), tuple(n * 6 + a for a in range(6))]; return ekle(ad, v, f, m, pah)

def kol(ad, boy, en, saat, z, m, geri=.25):
    a = -saat; o = ekle(ad, [(-en / 2, -geri, 0), (en / 2, -geri, 0), (en / 2, boy * .8, 0), (0, boy, 0), (-en / 2, boy * .8, 0)] + [(-en / 2, -geri, .03), (en / 2, -geri, .03), (en / 2, boy * .8, .03), (0, boy, .03), (-en / 2, boy * .8, .03)],
        [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], m, .008, False); o.location.z = z; o.rotation_euler.z = a; return o

def kadran(r, z, zemin, isaret, sayi=12, takvim=False, saniye=None, saat=(10, 9), alt=False):
    torna('kadran', [(0, z), (r, z)], zemin)
    for i in range(sayi if sayi else 0):
        a = 2 * math.pi * i / sayi; ana = i % (sayi // 4) == 0; b = .34 if ana else .22
        if takvim and i == sayi // 4 or alt and i == sayi // 2: continue
        kutu('isaret', (.11 if ana else .06, b, .05), (math.sin(a) * (r - .2 - b / 2), math.cos(a) * (r - .2 - b / 2), z + .03), isaret, .012, (0, 0, -a))
    for i in range(60):
        a = 2 * math.pi * i / 60; kutu('dakika', (.018, .07, .01), (math.sin(a) * (r - .09), math.cos(a) * (r - .09), z + .008), isaret, 0, (0, 0, -a))
    if takvim:
        kutu('pencere', (.42, .32, .03), (r - .43, 0, z + .015), isaret, .01); kutu('takvim', (.34, .24, .03), (r - .43, 0, z + .025), mal('kagit', (.9, .9, .87)), .005)
        s = mal('rakam', (.01, .01, .012), 0, .6)   # 17
        for b, x, y in (((.026, .15, .01), -.06, 0), ((.026, .15, .01), .08, 0), ((.09, .026, .01), .05, .062)): kutu('rakam', b, (r - .43 + x, y, z + .045), s, 0)
    if alt:
        torna('alt kadran', [(.42, z + .012), (.40, z + .03), (.38, z + .012)], isaret, 0, -r * .48); kol('alt kol', .3, .03, 2.2, z + .04, isaret, .06).location.y = -r * .48
    s, d = saat; kol('akrep', r * .52, .15, 2 * math.pi * (s + d / 60) / 12, z + .07, isaret); kol('yelkovan', r * .8, .10, 2 * math.pi * d / 60, z + .11, isaret)
    if saniye: kol('saniye', r * .86, .03, 2 * math.pi * 36 / 60, z + .15, saniye, .5)
    silindir('gobek', .1, .08, (0, 0, z + .12), saniye or isaret)

def govde(m, r=2., bezel=None, tac=True):
    torna('govde', [(r - .22, -.35), (r - .05, -.3), (r, -.15), (r, .28), (r - .06, .36), (r - .1, .38)], m)
    torna('bezel', [(r - .04, .34), (r - .10, .52), (r - .20, .56), (r - .30, .50), (r - .34, .28)], bezel or m)
    for sx in (-1, 1):
        for sy in (-1, 1): kutu('kulak', (.32, .95, .42), (sx * 1.18, sy * (r - .08), .0), m, .09, (sy * R(-14), 0, 0))
    if tac:
        silindir('tac boynu', .13, .2, (r - .05, 0, .03), m, (0, R(90), 0)); o = silindir('tac', .24, .28, (r + .1, 0, .03), m, (0, R(90), 0), .05)
        for i in range(24):
            a = 2 * math.pi * i / 24; kutu('tirtik', (.2, .03, .03), (r + .24, math.cos(a) * .24, .03 + math.sin(a) * .24), m, 0, (a, 0, 0))

def bakla(m, orta, y1=5.3):   # çelik kordon: üç sıralı baklalar
    for sy in (-1, 1):
        y = 2.05; i = 0
        while y < y1:
            en = 1.0 - .018 * i; eg = math.atan(.06 * max(0, y - 1.6)) * -sy
            for x, e, mm in ((-1, .62, m), (0, .84, orta), (1, .62, m)):
                kutu('bakla', (e * en, .40, .26), (x * .74 * en, sy * y, z_kayis(y) - .1), mm, .06, (eg, 0, 0))
            y += .43; i += 1

def kayis_deri(m, dikis, toka):
    serit('ust', 2., 1.65, .2, 1.85, 5.3, m, .05); serit('alt', 2., 1.6, .2, -1.85, -5.3, m, .05)
    for sy in (-1, 1):
        for sx in (-1, 1):
            for i in range(17): y = 2.15 + i * .185; e = (2. - .11 * (y - 1.85)) / 2 - .13; kutu('dikis', (.035, .11, .03), (sx * e, sy * y, z_kayis(y) + .035), dikis, .01, (math.atan(.06 * max(0, y - 1.6)) * -sy, 0, 0))
    if toka: [silindir('delik', .06, .02, (0, -3.7 - i * .42, z_kayis(3.7 + i * .42) + .066), toka, (math.atan(.06 * (2.1 + i * .42)), 0, 0), .005) for i in range(4)]

BEYAZ = lambda: mal('beyaz kadran', (.86, .85, .81), 0, .35, kat=.4); SIYAH = lambda: mal('siyah kadran', (.012, .013, .016), 0, .3, kat=.5)
def saat_celik(): m = CELIK(); govde(m); bakla(m, mal('orta', (.72, .74, .77), 1, .1)); kadran(1.66, .3, mal('mavi kadran', (.012, .05, .15), .3, .28, kat=.6), CELIK(), saniye=mal('turuncu', (.85, .2, .04)))
def saat_deri(): govde(ALTIN()); kayis_deri(mal('taba deri', (.20, .075, .028), 0, .5, .35, 16), mal('dikis', (.72, .58, .38)), mal('delik', (.02, .012, .01))); kadran(1.66, .3, BEYAZ(), ALTIN())
def saat_klasik(): govde(CELIK()); kayis_deri(mal('siyah deri', (.014, .013, .013), 0, .42, .35, 16), mal('dikis', (.05, .05, .05)), mal('delik', (.004, .004, .004))); kadran(1.66, .3, BEYAZ(), mal('lacivert isaret', (.015, .03, .09), .6, .3), alt=True)
def saat_spor():
    m = KOYU(); b = mal('bezel', (.012, .012, .014), .2, .35); govde(m, bezel=b); serit('ust', 2.1, 1.8, .24, 1.8, 5.3, mal('kaucuk', (.018, .02, .023), 0, .62), .07); serit('alt', 2.1, 1.8, .24, -1.8, -5.3, mal('kaucuk2', (.018, .02, .023), 0, .62), .07)
    for sy in (-1, 1):
        for i in range(8): y = 2.5 + i * .34; kutu('oluk', (1.15, .1, .06), (0, sy * y, z_kayis(y) + .075), mal('oluk', (.03, .033, .037), 0, .5), .02, (math.atan(.06 * max(0, y - 1.6)) * -sy, 0, 0))
    for i in range(12): a = 2 * math.pi * i / 12; kutu('bezel cizgisi', (.05, .12, .02), (math.sin(a) * 1.82, math.cos(a) * 1.82, .56), mal('cizgi', (.8, .8, .8)), 0, (0, 0, -a))
    kadran(1.62, .3, SIYAH(), mal('fosfor', (.78, .86, .74), 0, .4), saniye=mal('kirmizi', (.75, .03, .02)))
def saat_takvim(): m = CELIK(); govde(m, bezel=ALTIN()); bakla(m, ALTIN()); kadran(1.66, .3, mal('yesil kadran', (.012, .07, .045), .3, .28, kat=.6), ALTIN(), takvim=True)
def saat_hasir():
    m = mal('gul', (.80, .44, .33), 1, .22); h = mal('hasir', (.78, .43, .33), 1, .34, 1., 9, True); govde(m); serit('ust', 1.9, 1.75, .1, 1.85, 5.3, h, .03); serit('alt', 1.9, 1.75, .1, -1.85, -5.3, h, .03)
    kadran(1.66, .3, mal('gri kadran', (.16, .17, .19), .5, .3, kat=.5), m)
def akilli():   # yuvarlak gövde, yanda iki düz tuş, ekranda rakamla saat ve haftalık adım çubukları
    m = mal('titan', (.30, .29, .27), 1, .38); k = mal('kayis', (.02, .075, .085), 0, .6); serit('ust', 2.3, 1.9, .24, 1.7, 5.3, k, .08); serit('alt', 2.3, 1.9, .24, -1.7, -5.3, k, .08)
    torna('govde', [(1.9, -.4), (2.15, -.3), (2.2, 0), (2.15, .34), (2.0, .44), (1.9, .44)], m); torna('ekran', [(0, .5), (1.7, .5), (1.86, .47), (1.92, .42)], mal('ekran', (.004, .004, .006), 0, .08, kat=1))
    for a in (28, -28): kutu('tus', (.22, .75, .24), (math.cos(R(a)) * 2.2, math.sin(R(a)) * 2.2, .05), m, .07, (0, 0, R(a)))
    def isik(ad, renk):
        k = mal(ad, renk, 0, .4); b = k.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*renk, 1); b.inputs['Emission Strength'].default_value = .7; return k
    ak, sari, gri = isik('ak', (.8, .85, .85)), isik('sari', (.9, .5, .04)), isik('gri', (.10, .28, .30))
    PARCA = {'0': 'abcdef', '1': 'bc', '9': 'abcdfg'}; YER = {'a': (0, .42, 1), 'g': (0, 0, 1), 'd': (0, -.42, 1), 'f': (-.2, .21, 0), 'b': (.2, .21, 0), 'e': (-.2, -.21, 0), 'c': (.2, -.21, 0)}
    for i, r in enumerate('1009'):
        for q in PARCA[r]: x, y, yatay = YER[q]; kutu('rakam', (.34, .075, .02) if yatay else (.075, .36, .02), ((-1.02, -.4, .4, 1.02)[i] + x, .5 + y, .52), ak, .01)
    for y in (.33, .67): kutu('nokta', (.09, .09, .02), (0, y, .52), ak, .01)
    for i, h in enumerate((.3, .5, .38, .7, .55, .82, .45)): kutu('cubuk', (.16, h, .02), (-.78 + i * .26, -1.15 + h / 2, .52), sari if i == 5 else gri, .01)
def cep():
    m = ALTIN(); torna('govde', [(1.9, -.4), (2.35, -.2), (2.45, .05), (2.35, .3), (2.2, .42), (2.05, .4), (1.98, .25)], m, 0, -.8); silindir('boyun', .28, .5, (0, 1.6, .05), m, (R(-90), 0, 0), .06); silindir('tac', .42, .34, (0, 2.0, .05), m, (R(-90), 0, 0), .08)
    boru('halka', [(math.sin(a) * .62, 2.75 + math.cos(a) * .62, .05) for a in [2 * math.pi * i / 64 for i in range(64)]], .1, m, True); o0 = set(bpy.data.objects); kadran(1.98, .25, BEYAZ(), mal('siyah', (.01, .01, .012)), alt=True)
    for o in set(bpy.data.objects) - o0: o.location.y += -.8
    for i in range(15):   # köstek
        t = i / 14; p = (.45 + t * 2.7, 3.35 + math.sin(t * 3.0) * .9, -.05); a = math.atan2(math.cos(t * 3.) * 2.7, 2.7)
        k = boru('zincir', [(math.cos(q) * .2, math.sin(q) * .11, 0) for q in [2 * math.pi * j / 32 for j in range(32)]], .035, m, True); k.location = p; k.rotation_euler = (R(65) if i % 2 else 0, 0, a)
def masa():
    a = mal('ceviz', (.13, .048, .018), 0, .38, .25, 3, True, kat=.5); p = ALTIN(); kutu('kasa', (6., 6., 1.2), (0, 0, -.2), a, .5).modifiers['p'].segments = 8; torna('cember', [(2.62, .38), (2.6, .56), (2.45, .6), (2.35, .5), (2.32, .4)], p); o0 = set(bpy.data.objects); kadran(2.33, .42, BEYAZ(), mal('siyah', (.012, .012, .015)))
def yuzuk(tas):
    m = CELIK(); e = R(50); o = torna('halka', [(1.74, -.42), (1.88, -.44), (2.0, -.36), (2.08, -.2), (2.11, 0), (2.08, .2), (2.0, .36), (1.88, .44), (1.74, .42), (1.70, .2), (1.69, 0), (1.70, -.2), (1.74, -.42)], m, n=160); o.rotation_euler = (e, 0, 0)
    if tas:
        for o in (torna('tas', [(0, .62), (.52, .56), (.78, .3), (.86, .12), (0, -.6)], mal('tas', (.012, .10, .32), 0, .02, cam=.55, kat=1), n=10), torna('yuva', [(.35, -.45), (.70, -.25), (.92, .05), (.94, .16), (.84, .18)], m, n=48)):
            o.location = (0, 2.45 * math.cos(e), 2.45 * math.sin(e)); o.rotation_euler = (e - math.pi / 2, 0, 0)
        bpy.data.objects['tas'].data.shade_flat()
def bileklik_gumus():
    m = CELIK(); n = 26
    for i in range(n):
        a = 2 * math.pi * i / n; k = boru('zincir', [(math.cos(q) * .46, math.sin(q) * .27, 0) for q in [2 * math.pi * j / 40 for j in range(40)]], .1, m, True); k.location = (math.cos(a) * 2.75, math.sin(a) * 2.35, .0); k.rotation_euler = (R(58) if i % 2 else R(-12), 0, math.atan2(math.cos(a) * 2.35, -math.sin(a) * 2.75))
def bileklik_deri():
    d = mal('orgu deri', (.10, .035, .016), 0, .45, .3, 14)
    for f in range(3):
        for y in (-.17, .17): boru('orgu', [((2.6 + .16 * math.cos(q * 22 + f * 2.094)) * math.cos(q), (2.3 + .16 * math.cos(q * 22 + f * 2.094)) * math.sin(q), y + .13 * math.sin(q * 22 + f * 2.094)) for q in [2 * math.pi * j / 720 for j in range(720)]], .125, d, True)
    k = silindir('kilit', .52, 1.2, (-.6, -2.3, 0), CELIK(), (0, R(90), 0), .08)
def kunye():
    m = CELIK(); kutu('levha', (3.0, .95, .16), (0, -2.2, .1), m, .07); n = 22
    for i in range(n):
        a = R(-52 + 284 * i / (n - 1)); k = boru('zincir', [(math.cos(q) * .38, math.sin(q) * .24, 0) for q in [2 * math.pi * j / 40 for j in range(40)]], .085, m, True); k.location = (math.cos(a) * 2.55, math.sin(a) * 2.3 - .35, 0); k.rotation_euler = (R(58) if i % 2 else R(-12), 0, math.atan2(math.cos(a) * 2.3, -math.sin(a) * 2.55))
def tespih():
    t = mal('kehribar', (.48, .11, .012), 0, .16, cam=.25, kat=.8); m = CELIK(); n = 33; d = 2 * math.pi / (n + 1)
    for i in range(n): a = -math.pi / 2 + d * (i + 1); kure('tane', .27, (math.cos(a) * 2.75, math.sin(a) * 2.6 + .8, 0), t, .95)
    boru('ip', [(math.cos(a) * 2.75, math.sin(a) * 2.6 + .8, 0) for a in [2 * math.pi * i / 96 for i in range(96)]], .04, mal('ip', (.05, .02, .01)), True)
    silindir('imame', .24, .95, (0, -1.8, 0), t, (R(90), 0, 0), .1); silindir('bilezik', .27, .14, (0, -2.72, 0), m, (R(90), 0, 0)); p = mal('puskul', (.055, .012, .012), 0, .6)
    for i in range(46): x = (i % 23 - 11) / 11; z = .1 if i > 22 else -.06; boru('puskul', [(x * .16, -2.8, z * .7), (x * .30, -3.4, z), (x * .36 + .02 * math.sin(i * 5), -4.35 - .06 * math.sin(i * 3), z)], .028, p)
def cakmak():   # ince uzun gövde, deri sarılı; üstte yan basmalı başlık ve alev ağzı
    m = ALTIN(); d = mal('cakmak deri', (.022, .055, .05), 0, .5, .3, 14); f = mal('firca altin', (.70, .47, .20), 1, .32, .15, 26, True)
    kutu('govde', (2.3, 5.2, .95), (0, -1.0, 0), f, .3); kutu('deri', (2.38, 3.6, 1.03), (0, -1.35, 0), d, .3); kutu('bas', (1.55, .95, .85), (-.36, 2.0, 0), m, .2); silindir('agiz', .2, .16, (-.55, 2.45, 0), KOYU(), (R(-90), 0, 0), .04)
    kutu('basma', (.62, 1.05, .7), (.76, 1.98, 0), KOYU(), .16, (0, 0, R(10))); [kutu('tirtik', (.4, .05, .04), (.76, 1.7 + i * .15, .36), m, .01, (0, 0, R(10))) for i in range(5)]; silindir('pencere', .16, .05, (0, .85, .47), m, pah=.02)
def gozluk():
    c = mal('cerceve', (.035, .014, .008), 0, .14, kat=1); g = mal('cam', (.03, .022, .012), .1, .04, kat=1)
    for s in (-1, 1):
        kon = []
        for i in range(96): q = 2 * math.pi * i / 96; u, w = math.cos(q), math.sin(q); kon.append((s * 1.72 + 1.42 * math.copysign(abs(u) ** .75, u), 1.18 * math.copysign(abs(w) ** .8, w) - .12 * u * s * w, 0))
        boru('cerceve', kon, .17, c, True); ekle('cam', [(s * 1.72, 0, .06)] + [(x, y, 0) for x, y, _ in kon], [(0, i + 1, (i + 1) % 96 + 1) for i in range(96)], g); boru('sap', [(s * 3.18, .62, -.03), (s * 3.34, .64, -.16), (s * 3.30, .64, -.42 - .16 * (s > 0)), (s * 2.6, .60, -.52 - .16 * (s > 0)), (s * -1.6, .44, -.55 - .16 * (s > 0)), (s * -2.3, .1, -.55 - .16 * (s > 0)), (s * -2.7, -.5, -.55 - .16 * (s > 0))], .12, c)
        kutu('mentese', (.12, .26, .1), (s * 3.12, .62, .14), ALTIN(), .02)
    boru('kopru', [(-.36, .42, 0), (-.18, .56, .05), (0, .6, .07), (.18, .56, .05), (.36, .42, 0)], .16, c)
def dugme():
    m = ALTIN(); t = mal('oniks', (.008, .008, .01), 0, .08, kat=1)
    for x, y, d in ((-1.35, .85, (R(-18), R(16), 0)), (1.35, -.75, (R(-14), R(-12), 0))):
        p = bpy.data.objects.new('dugme', None); bpy.context.collection.objects.link(p); o0 = set(bpy.data.objects); torna('kenar', [(0, -.2), (1.3, -.2), (1.42, -.08), (1.42, .14), (1.32, .26), (1.18, .26), (1.12, .16)], m); torna('tas', [(0, .26), (.6, .24), (1.0, .19), (1.14, .13)], t)
        for o in set(bpy.data.objects) - o0: o.parent = p
        p.location = (x, y, 0); p.rotation_euler = d
def kalem():
    p = bpy.data.objects.new('kalem', None); bpy.context.collection.objects.link(p); o0 = set(bpy.data.objects); k = mal('lake', (.012, .03, .085), .2, .12, kat=1); m = ALTIN(); d = (R(-90), 0, 0)
    for ad, pr, mm in (('uc', [(0, -4.9), (.05, -4.88), (.09, -4.5), (.3, -3.6), (.34, -3.5)], m), ('govde', [(.34, -3.5), (.42, -2.0), (.44, .1)], k), ('bilezik', [(.44, .1), (.49, .14), (.49, .4), (.46, .44)], m), ('kapak', [(.46, .44), (.45, 2.5), (.38, 4.2)], k), ('tepe', [(.38, 4.2), (.41, 4.25), (.38, 4.5), (.2, 4.62), (0, 4.65)], m)): torna(ad, pr, mm, n=64).rotation_euler = d
    kutu('klips', (.16, 2.5, .08), (0, 2.9, .56), m, .03); kutu('klips dibi', (.16, .12, .3), (0, 4.1, .45), m, .02)
    for o in set(bpy.data.objects) - o0: o.parent = p
    p.rotation_euler = (0, 0, R(-38))

def kilif():
    d = mal('kilif deri', (.16, .055, .02), 0, .5, .3, 14); dk = mal('dikis', (.72, .58, .38)); kutu('arka', (3.4, 5.2, .35), (0, 0, 0), d, .16); kutu('kapak', (3.5, 2.2, .2), (0, 1.55, .3), d, .09); kutu('dil', (.9, 1.0, .16), (0, .3, .34), d, .07); silindir('citcit', .2, .1, (0, .1, .42), ALTIN())
    for i in range(17):
        for s in (-1, 1): kutu('dikis', (.035, .15, .03), (s * 1.55, -2.35 + i * .165, .18), dk, .01)
    for i in range(15): kutu('dikis', (.14, .035, .03), (-1.4 + i * .2, -2.45, .18), dk, .01)
def hediye():
    k = mal('kutu', (.02, .09, .10), 0, .45); s = mal('kurdele', (.75, .42, .10), .2, .3); kutu('kutu', (4., 4., 2.2), (0, 0, 0), k, .08); kutu('kapak', (4.25, 4.25, .7), (0, 0, 1.2), k, .08)
    kutu('serit', (.6, 4.29, .74), (0, 0, 1.2), s, .03); kutu('serit', (4.29, .6, .74), (0, 0, 1.2), s, .03); kutu('serit', (.6, 4.04, 2.2), (0, 0, 0), s, .02); kutu('serit', (4.04, .6, 2.2), (0, 0, 0), s, .02)
    for a in (35, 145, 215, 325):
        n = 40; v = []; q = R(a)
        for i in range(n + 1): t = 2 * math.pi * i / n; x = .85 * (1 - math.cos(t)); h = .62 * math.sin(t) * (.4 + x / 1.7) + 1.95; v += [(x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q), h) for y in (-.26, .26)]
        o = ekle('fiyonk', v, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n)], s); o.modifiers.new('kalin', 'SOLIDIFY').thickness = .05
    kure('dugum', .3, (0, 0, 1.95), s, .7)

URUN = {'kilif': kilif, 'hediye': hediye, 'saat-celik': saat_celik, 'saat-deri': saat_deri, 'saat-klasik': saat_klasik, 'saat-spor': saat_spor, 'saat-takvim': saat_takvim, 'saat-hasir': saat_hasir, 'akilli': akilli, 'cep-saati': cep, 'masa-saati': masa, 'yuzuk': lambda: yuzuk(False), 'yuzuk-tasli': lambda: yuzuk(True),
        'bileklik-gumus': bileklik_gumus, 'bileklik-deri': bileklik_deri, 'kunye': kunye, 'tespih': tespih, 'cakmak': cakmak, 'gozluk': gozluk, 'kol-dugmesi': dugme, 'kalem': kalem}
DON = {**{k: 20 for k in ('saat-celik', 'saat-deri', 'saat-klasik', 'saat-spor', 'saat-takvim', 'saat-hasir', 'akilli')}, 'hediye': 24, 'cakmak': 8, 'kilif': 14, 'gozluk': 8}   # kameranın dönüşü
EGIM = {'hediye': 40, 'kilif': 16, 'gozluk': 14, 'cakmak': 20, 'masa-saati': 16, 'yuzuk': 8, 'yuzuk-tasli': 8}

for ad, yap in URUN.items():
    if SEC and ad not in SEC: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; yap(); bpy.context.view_layer.update()
    urun = [o for o in s.objects if o.type in ('MESH', 'CURVE')]; dg = bpy.context.evaluated_depsgraph_get(); kose = [o.matrix_world @ Vector(c) for o in urun for c in o.evaluated_get(dg).bound_box]
    mn = Vector(map(min, zip(*kose))); mx = Vector(map(max, zip(*kose))); orta = (mn + mx) / 2
    z = torna('zemin', [(0, 0), (60, 0)], mal('zemin', (1, 1, 1), 0, .9)); z.location = (0, 0, mn.z - .02); z.is_shadow_catcher = True
    k = bpy.data.cameras.new('k'); ko = bpy.data.objects.new('k', k); s.collection.objects.link(ko); s.camera = ko; k.type = 'PERSP'; k.lens = 85; e = R(EGIM.get(ad, 12)); ko.rotation_euler = (e, 0, R(DON.get(ad, 0))); yon = ko.rotation_euler.to_matrix() @ Vector((0, 0, 1)); s.render.resolution_x = s.render.resolution_y = 720; bpy.context.view_layer.update()
    ko.location, _ = ko.camera_fit_coords(dg, [c for v in kose for c in v]); ko.location += yon * (ko.location - orta).length * .05
    for yer, guc, boy in (((-7, 7, 11), 1500, 7), ((9, 3, 8), 650, 5), ((0, -10, 7), 450, 9)):
        i = bpy.data.lights.new('i', 'AREA'); i.energy = guc; i.size = boy; io = bpy.data.objects.new('i', i); s.collection.objects.link(io); io.location = Vector(yer) + orta; io.rotation_euler = (io.location - orta).to_track_quat('Z', 'Y').to_euler()
    # stüdyo ortamı: üstte açık, yanlarda koyu şeritler (metalde yansıma çizgileri)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; c = n.new('ShaderNodeTexCoord'); dl = n.new('ShaderNodeTexWave'); dl.inputs['Scale'].default_value = .9; dl.inputs['Distortion'].default_value = 1.5; r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.10, .11, .12, 1); r.color_ramp.elements[1].color = (1, 1, 1, 1)
    l.new(c.outputs['Generated'], dl.inputs['Vector']); l.new(dl.outputs['Color'], r.inputs['Fac']); l.new(r.outputs['Color'], n['Background'].inputs['Color']); n['Background'].inputs['Strength'].default_value = .55
    s.render.engine = 'CYCLES'; s.cycles.samples = 128; s.cycles.use_denoising = True; s.render.film_transparent = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - High Contrast'; s.view_settings.exposure = -.15
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = os.path.join(CIK, ad + '.png'); bpy.ops.render.render(write_still=True); print('URUN', ad)
