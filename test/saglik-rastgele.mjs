/* Rastgele çok cihazlı sınama: hiçbir Sofra girişi "hiçbir yerde" kalmaz. Gerçek www/esitle.js + www/saglik-cihazda.js (güncel cihaz) ve
   test/esitle-v1.js (eski cihaz); sahte depo, saat ve iCloud (son yazan kazanır). Tarayıcısız, tohumlu.
   Sayılan: güncel cihazın bir açılışı, dönüşü ya da iCloud'a yazışı yüzünden yaşayan cihazların deposundan ve sunucudan tümüyle çıkan giriş.
   Sayılmayan: eski sürümün kendi ezmeleri, kullanıcının sildiği, kaybolan ya da silinen cihazla giden.
   Kapsam dışı: iCloud'un günlerce bayat kalıp hiç haber vermemesi (bayat kopya yalnız cihazın ilk açılışında sınanır).
   Kullanım: node test/saglik-rastgele.mjs [koşu=1500] [ilk tohum=1]   (KOK=klasör: başka bir sürümü sınar) */
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const BU = fileURLToPath(new URL('..', import.meta.url)), KOK = process.env.KOK || BU, KOSU = +(process.argv[2] || 1500), ILK = +(process.argv[3] || 1);
const o = (k) => readFileSync(k, 'utf8'), haric = o(KOK + '/www/index.html').match(/<script>([^<]*ESITLE_HARIC[^<]*)<\/script>/)[1];
const ARG = ['window', 'localStorage', 'sessionStorage', 'document', 'navigator', 'location', 'Storage', 'Date', 'setTimeout', 'clearTimeout'];
const YENI = [haric, o(KOK + '/www/esitle.js'), o(KOK + '/www/saglik-cihazda.js')].map((x) => new Function(...ARG, x)), ESKI = [new Function(...ARG, o(BU + '/test/esitle-v1.js'))];
const SAAT = 36e5, GUN = 24 * SAAT, K = 'sofra.v1';
let r, T, no; const sans = (p) => r() < p, tam = (n) => Math.floor(r() * n), sec = (l) => l[tam(l.length)];
const tohum = (a) => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const mikro = async () => { for (let i = 0; i < 12; i++) await null; };
// Her giriş tek bir altı haneli sayı taşır
const izler = (s, k) => { for (const m of (s || '').matchAll(/(?<!\d)1\d{5}(?!\d)/g)) k.add(m[0]); return k; };
const saglikMi = (s) => { try { return typeof JSON.parse(s).v === 'string'; } catch { return false; } };

class Dunya {
  constructor() { this.sunucu = {}; this.c = []; this.kayip = new Set(); this.dusen = new Set(); this.silinen = new Set(); this.erken = 0; }
  hepsi() { const k = izler(this.sunucu[K], new Set()); for (const c of this.c) { c.izler(k); izler(c.bekleyen[K], k); } return k; }
  async izle(c, is, v1) { const a = this.hepsi(), y = c.izler(new Set()); await is(); if (c.eski || v1) return;   // v1: güncellemeden önce eski sürümün sıraya koyduğu yazış
    const b = this.hepsi(), z = c.izler(new Set()); for (const x of a) if (!b.has(x) && !this.silinen.has(x)) this.kayip.add(x); for (const x of y) if (!z.has(x)) this.dusen.add(x); }
  async esitle(bayat) {
    for (const c of this.c) if (c.ag && c !== bayat) await this.izle(c, () => { Object.assign(this.sunucu, c.bekleyen); c.bekleyen = {}; }, saglikMi(c.bekleyen[K]));
    for (const c of this.c) if (c.ag && c !== bayat) Object.assign(c.kv, this.sunucu);
  }
}
class Cihaz {
  constructor(d, eski) { this.d = d; this.eski = eski; this.ls = new Map(); this.kv = {}; this.bekleyen = {}; this.ag = true; this.kay = 0; this.acilis = 0; this.gordu = null; d.c.push(this); }
  izler(k) { for (const [a, v] of this.ls) if (a === K || a === K + '·eski' || a === '_sofra-buluttan' || a === '_sofra-foto.v1') izler(v, k); return k; }
  sayfa() {
    const c = this, zam = new Map(), din = {}, s = { zam, din, yenile: false }; let zn = 0; this.s = s;
    class Storage { getItem(k) { return this.m.has(String(k)) ? this.m.get(String(k)) : null; } setItem(k, v) { this.m.set(String(k), String(v)); if (this.yaz) this.yaz(); } removeItem(k) { this.m.delete(String(k)); if (this.yaz) this.yaz(); } clear() { this.m.clear(); } key(i) { return [...this.m.keys()][i]; } get length() { return this.m.size; } }
    const ls = new Storage(), ss = new Storage(); Object.defineProperty(ls, 'm', { value: this.ls }); Object.defineProperty(ls, 'yaz', { value: () => this.disk.push(new Map(this.ls)) }); Object.defineProperty(ss, 'm', { value: this.oturum });
    const P = {
      oku: async () => { const v = c.kv[K]; if (!c.eski && saglikMi(v) && (!c.gordu || c.gordu.v !== v)) c.gordu = { v, t: T, n: c.acilis }; return { degerler: { ...c.kv }, icloud: true }; },
      yaz: async ({ degerler: g }) => { if (!c.eski && K in g && saglikMi(c.kv[K])) { if (T - c.gordu.t < GUN || c.acilis - c.gordu.n < 3) c.d.erken++; } Object.assign(c.kv, g); Object.assign(c.bekleyen, g); },
      addListener: (n, f) => (din[n] = din[n] || []).push(f) };
    const dinle = (n, f) => (din[n] = din[n] || []).push(f);
    const w = { localStorage: ls, sessionStorage: ss, addEventListener: dinle, Capacitor: { isNativePlatform: () => true, Plugins: { Esitle: P } } };
    const doc = { visibilityState: 'visible', addEventListener: dinle, querySelector: () => null };
    for (const f of this.eski ? ESKI : YENI) f(w, ls, ss, doc, { get onLine() { return c.ag; } }, { reload: () => { s.yenile = true; } }, Storage, { now: () => T + c.kay }, (g, ms) => { zam.set(++zn, { t: T + (ms || 0), g }); return zn; }, (n) => zam.delete(n));
  }
  async gec(ms) {
    const son = T + ms; await mikro();
    for (let i = 0; i < 50; i++) {
      if (this.s.yenile) { this.sayfa(); await mikro(); }
      let en = null; for (const [n, z] of this.s.zam) if (z.t <= son && (!en || z.t < en[1].t)) en = [n, z];
      if (!en) break; this.s.zam.delete(en[0]); T = Math.max(T, en[1].t); en[1].g(); await mikro();
    }
    T = son;
  }
  // kes: açılıştan hemen sonra kapanır, deponun son yazışlarının bir kısmı diske inmemiştir
  async ac(kes) { this.acilis++; this.oturum = new Map(); this.disk = [new Map(this.ls)]; this.sayfa(); await this.gec(kes ? 100 : 20000); if (kes) { const y = sec(this.disk); this.ls.clear(); for (const [k, v] of y) this.ls.set(k, v); this.s = null; } }
  async don() { if (!this.s) return; for (const n of ['degisti', 'visibilitychange']) for (const f of this.s.din[n] || []) f({}); await this.gec(20000); }
  // Sofra'nın yazışı (iframe: esitle.js kancasının dışında)
  gir() {
    const once = this.izler(new Set());
    let s = {}; try { s = JSON.parse(this.ls.get(K)) || {}; } catch { /* yok */ }
    s = { lang: 'tr', mode: 'free', profile: null, days: {}, weights: [], inbox: [], plan: null, hlog: { bp: [], glu: [], sleep: [], waist: [] }, updatedAt: 0, ...s };
    const an = T + this.kay, g = '2026-12-0' + (1 + tam(6)), n = no++, tur = tam(7), d = s.days[g] || { meals: { b: [], l: [], d: [], s: [] }, water: 0, wlog: [], steps: 0, ex: [], updatedAt: 0 };
    if (tur < 5) { s.days[g] = d; d.updatedAt = an; }
    if (tur < 2) d.meals[sec(['b', 'l', 'd', 's'])].push({ id: 'k' + String.fromCharCode(97 + tam(26)) + '-' + n, kcal: 50 });
    else if (tur === 2) { d.water += 200; d.wlog.push({ t: n, ml: 200 }); } else if (tur === 3) d.ex.push({ id: 'walk', min: n, kcal: 40 });
    else if (tur === 4) { const f = JSON.parse(this.ls.get('_sofra-foto.v1') || '{}'); (f[g] = f[g] || []).push({ id: 'f-' + n, slot: 'b' }); this.ls.set('_sofra-foto.v1', JSON.stringify(f)); }
    else if (tur === 5) s.hlog.bp.push({ d: g, id: 'b-' + n, s: 120, di: 80 }); else { const w = s.weights.find((x) => x.d === g); if (w) w.kg = n; else s.weights.push({ d: g, kg: n }); }
    if (sans(.1)) { const l = d.meals.b; if (l.length) l.pop(); }
    if (sans(.1)) s.profile = { name: 'P' };
    s.updatedAt = an; this.ls.set(K, JSON.stringify(s));
    const simdi = this.izler(new Set()); for (const x of once) if (!simdi.has(x)) this.d.silinen.add(x);
  }
}
async function kos(t) {
  r = tohum(t); T = 1.79e12; no = 100000; const d = new Dunya();
  for (let i = 2 + tam(2); i--;) { const c = new Cihaz(d, sans(.7)); if (sans(.3)) c.kay = (tam(2) ? 1 : -1) * tam(400) * GUN; if (sans(.8)) c.gir(); }
  for (let i = 0; i < 16; i++) {
    T += sec([60000, SAAT, 6 * SAAT, 26 * SAAT]); const c = sec(d.c), x = r();
    if (x < .3) { c.gir(); if (c.s && sans(.5)) { await d.izle(c, () => c.don()); await d.esitle(); } }
    else if (x < .8) {
      if (c.eski && sans(.3)) c.eski = false;
      await d.esitle(!c.acilis && !c.eski && sans(.4) ? c : null); await d.izle(c, () => c.ac(sans(.2))); await d.esitle();
    } else if (x < .86) c.ag = !c.ag;
    else if (x < .92) c.kay = c.kay ? 0 : (tam(2) ? 1 : -1) * tam(400) * GUN;       // saat bozulur ya da düzelir
    else if (d.c.length > 1 && x < .96) d.c.splice(d.c.indexOf(c), 1);              // cihaz kayboldu
    else { c.ls.clear(); c.s = null; c.gordu = null; c.eski = false; c.acilis = 0; }                // silinip güncel sürüm kuruldu
  }
  // Herkes günceller ve günde bir açar: bulut boşalmalı, giriş kaybolmamalı
  for (const c of d.c) { c.eski = false; c.ag = true; c.kay = 0; c.s = null; }
  await d.esitle();
  for (let i = 0; i < 9; i++) { T += 25 * SAAT; for (const c of d.c) { await d.esitle(); await d.izle(c, () => c.ac()); await d.esitle(); } }
  return { kayip: d.kayip.size, dusen: d.dusen.size, erken: d.erken, kalan: +saglikMi(d.sunucu[K]) };
}
const top = { kayip: 0, dusen: 0, erken: 0, kalan: 0 }, ilk = {}, bas = Date.now(); let giris = 0;
for (let t = ILK; t < ILK + KOSU; t++) { const s = await kos(t); giris += no - 100000; for (const k in top) if (s[k]) { top[k]++; ilk[k] = ilk[k] ?? t; } }
console.log(`${KOSU} koşu, ${giris} giriş, ${((Date.now() - bas) / 1000).toFixed(1)} sn`);
const AD = { kayip: 'giriş hiçbir yerde kalmadı', dusen: 'giriş güncel cihazdan düştü', erken: 'bulut kopyası erken kaldırıldı (24 saat ya da üç açılış dolmadan)', kalan: 'bulut kopyası sonunda da kaldırılmadı' };
let hata = 0; for (const k in top) { hata += top[k]; console.log(top[k] ? 'HATA  ' : 'tamam ', AD[k] + ':', top[k], 'koşu', top[k] ? `(ilk tohum ${ilk[k]})` : ''); }
process.exit(hata ? 1 : 0);
