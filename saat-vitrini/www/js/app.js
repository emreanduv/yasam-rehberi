/* Saat Vitrini — Bir Mr. Anduv! yapımıdır.
   Veri: GitHub'da zamanlanmış tarama (tools/veri_guncelle.py) → VERI_URL; ağ yoksa son kayıt, o da yoksa uygulamayla gelen ilk veri.
   Satış yok: her ürün satıcının kendi sitesine gider. Kişisel veri toplanmaz; takip listesi yalnız cihazda tutulur. */
(() => {
  'use strict';
  const VERI_URL = 'https://raw.githubusercontent.com/emreanduv/yasam-rehberi/saat-veri/vitrin.json';
  const SAYFA = 40;
  const $ = (s, el = document) => el.querySelector(s);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' }[c]));
  // dil: www/dil.js (ortak dosya) sorar ve saklar; ekrandaki her yazı T('Türkçe', 'English'). Ürün ve satıcı adları veridir, çevrilmez (lang="tr"); köşe yazılarının İngilizcesi kose.json'da
  const EN = window.DIL?.kod === 'en', T = (tr, en) => EN ? en : tr;
  const NF = new Intl.NumberFormat(T('tr-TR', 'en-GB'), { maximumFractionDigits: 0 }), yuz = (n) => T(`%${n}`, `${n}%`);
  const tl = (n) => '₺' + NF.format(Math.round(n));
  const katla = (s) => String(s || '').toLocaleLowerCase('tr-TR').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ı/g, 'i');
  const AY = T('Ocak,Şubat,Mart,Nisan,Mayıs,Haziran,Temmuz,Ağustos,Eylül,Ekim,Kasım,Aralık', 'January,February,March,April,May,June,July,August,September,October,November,December').split(',');
  // Türkiye saati (yıl boyu UTC+3): gün ve saat, cihaz hangi ülkede olursa olsun Türkiye'ninki; UTC alıcılarıyla okunur
  const trt = (ms = Date.now()) => new Date(ms + 3 * 3600e3);
  const tarih = (iso) => { const d = trt(Date.parse(iso)); return isNaN(d) ? '' : `${d.getUTCDate()} ${AY[d.getUTCMonth()]} ${String(d.getUTCHours()).padStart(2,'0')}:${String(d.getUTCMinutes()).padStart(2,'0')}`; };

  // ── dışarıdan gelen veri: yalnız https bağlantı; bozuk kayıt atlanır, önbelleğe de yazılmaz ──
  const https = (u) => { try { return typeof u === 'string' && new URL(u).protocol === 'https:'; } catch(e){ return false; } };
  const yazi = (v) => typeof v === 'string' && v.trim() !== '';
  const varMi = (o, a) => Object.prototype.hasOwnProperty.call(o, a);
  const metin = (v) => typeof v === 'string', dizi = (v) => Array.isArray(v) && v.every(metin), sayi = (v) => typeof v === 'number' && Number.isFinite(v), an = (v) => metin(v) && Number.isFinite(Date.parse(v));
  // kullanılan alanlar ve türleri: türü tutmayan kayıt atlanır, listede olmayan alan (satıcının fotoğraf adresi gibi) alınmaz
  const ALAN = { id: yazi, marka: yazi, ad: yazi, satici: yazi, site: yazi, url: https, fiyat: (v) => sayi(v) && v > 0, eski: sayi, indirim: sayi, model: metin, cins: metin, tur: metin, ozellik: dizi, stok: (v) => typeof v === 'boolean' };
  const BOS = new Set(['eski', 'indirim', 'model', 'cins', 'tur']);   // boş (null) gelebilenler
  const kayitAl = (u) => { if(!u || typeof u !== 'object' || ['id', 'marka', 'ad', 'satici', 'site', 'url', 'fiyat'].some((a) => !varMi(u, a))) return null;
    const o = {}; for(const a in ALAN) if(varMi(u, a) && (u[a] !== null || !BOS.has(a))){ if(!ALAN[a](u[a])) return null; o[a] = u[a]; } return o; };
  const temiz = (v) => { if(!an(v?.checkedAt) || !Array.isArray(v.items)) return null; const items = v.items.map(kayitAl).filter(Boolean); return items.length ? { checkedAt: v.checkedAt, items } : null; };
  // marka/bölüm rengi yazıda da kullanılıyor: açık zeminde en az 4,5:1 olana dek koyulaştırılır
  const parlak = (h) => { const [r, g, b] = [1, 3, 5].map((i) => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return c <= .03928 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; }); return .2126 * r + .7152 * g + .0722 * b; };
  const koyu = (h) => { if(!/^#[0-9a-f]{6}$/i.test(h)) return '#173b40'; while((parlak('#fbf7ef') + .05) / (parlak(h) + .05) < 4.6) h = '#' + [1, 3, 5].map((i) => Math.floor(parseInt(h.slice(i, i + 2), 16) * .94).toString(16).padStart(2, '0')).join(''); return h; };

  // ── kalıcı kayıt (Capacitor Preferences varsa o, yoksa localStorage) ──
  const Pref = window.Capacitor?.Plugins?.Preferences;
  const kayit = {
    async al(k, v0){ try { if(Pref){ const r = await Pref.get({ key:k }); return r.value ? JSON.parse(r.value) : v0; } const r = localStorage.getItem(k); return r ? JSON.parse(r) : v0; } catch(e){ return v0; } },
    async koy(k, v){ try { const s = JSON.stringify(v); if(Pref) await Pref.set({ key:k, value:s }); else localStorage.setItem(k, s); } catch(e){} },
  };

  let V = null, KOSE = { koleksiyon: [], ustalar: [], renk: {} };
  let takip = {};                       // id → { fiyat (eklendiğindeki), t, ad, marka, img }
  const durum = { ekran: 'vitrin', bolum: 'tumu', ara: '', markalar: new Set(), min: '', max: '', cins: '', indirimli: false, sira: 'karisik', goster: SAYFA };

  const KIM = { __proto__: null, 'Erkek': T('Erkek', 'Men'), 'Kadın': T('Kadın', 'Women'), 'Unisex': 'Unisex', 'Çocuk': T('Çocuk', 'Children') };
  const renk = (m) => koyu(varMi(KOSE.renk, m) ? KOSE.renk[m] : '#173b40');
  const tur = (u) => ['akilli', 'aksesuar', 'kulup'].includes(u.tur) ? u.tur : 'saat';
  const BOLUM = [['tumu',T('Tümü','All')], ['saat',T('Saat','Watches')], ['akilli',T('Akıllı Saat','Smartwatches')], ['aksesuar',T('Aksesuar','Accessories')], ['kulup',T('Kulüp','Clubs')]];

  // ── karışık sıra: her marka güne göre karışır; uygun · orta · pahalı sırayla, yan yana aynı marka gelmez ──
  const gunTohum = () => { const d = new Date(); return d.getFullYear() * 1000 + d.getMonth() * 40 + d.getDate(); };
  function karistir(a, t){ t >>>= 0; const r = () => { t += 0x6D2B79F5; let x = Math.imul(t ^ t >>> 15, 1 | t); x ^= x + Math.imul(x ^ x >>> 7, 61 | x); return ((x ^ x >>> 14) >>> 0) / 4294967296; };
    for(let i = a.length - 1; i > 0; i--){ const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  function karisikSira(list){
    const by = Object.create(null); list.forEach((u) => (by[u.marka] = by[u.marka] || []).push(u));
    const ms = Object.keys(by); ms.forEach((m, i) => karistir(by[m], gunTohum() * 31 + i)); karistir(ms, gunTohum());
    const out = []; while(ms.some((m) => by[m].length)) for(const m of ms) if(by[m].length) out.push(by[m].shift());
    if(out.length < 6) return out;
    const f = out.map((u) => u.fiyat).sort((a, b) => a - b), e1 = f[Math.floor(f.length / 3)], e2 = f[Math.floor(f.length * 2 / 3)];
    const dl = [[], [], []]; out.forEach((u) => dl[u.fiyat < e1 ? 0 : u.fiyat < e2 ? 1 : 2].push(u));
    const sonuc = []; let i = 0;
    while(dl.some((d) => d.length)){ const d = dl[[1, 2, 0][i++ % 3]]; if(!d.length) continue; const o = sonuc[sonuc.length - 1];
      let k = 0; while(o && k < d.length - 1 && k < 6 && d[k].marka === o.marka) k++; sonuc.push(d.splice(k, 1)[0]); }
    return sonuc;
  }

  // ── veri ──
  async function zamanli(url, ms){ const c = new AbortController(); const t = setTimeout(() => c.abort(), ms);
    try { const r = await fetch(url, { signal: c.signal, cache: 'no-store' }); if(!r.ok) throw new Error(r.status); return await r.json(); } finally { clearTimeout(t); } }
  let guncel = true;   // son denemede internetten taze veri alındı mı
  // son taramanın yaşı bugüne göre ölçülür: 48 saati geçtiyse üstte uyarı çıkar
  const yasGun = (iso) => (Date.now() - Date.parse(iso)) / 864e5;
  // cihazın saati taramadan gerideyse yaş ölçülemez; liste "güncel" sayılmaz (1 saate kadar fark olağan)
  const saatGeri = () => yasGun(V.checkedAt) < -1 / 24, taze = () => guncel && !saatGeri() && yasGun(V.checkedAt) <= 2;
  function agNotu(){
    const g = Math.floor(yasGun(V.checkedAt)), n = $('#agNot'); n.hidden = taze();
    if(n.hidden) return;
    const an = tarih(V.checkedAt);
    const metin = saatGeri() ? T(`Cihazının saati geride görünüyor, listenin güncel olup olmadığı anlaşılamıyor. Tarama: ${an}`, `Your device clock seems to be behind, so we can't tell whether the list is up to date. Last scan: ${an}`)
      : guncel ? T(`Bu liste ${g} gün önce tarandı (fiyatlar değişmiş olabilir): ${an}`, `This list was scanned ${g} days ago (prices may have changed): ${an}`)
      : T(`Güncel veri için internet gerekir. Gösterilen: ${an}${g >= 2 ? ` (${g} gün önce)` : ''}`, `You need the internet for the latest list. Showing: ${an}${g >= 2 ? ` (${g} days ago)` : ''}`);
    n.innerHTML = `<span>${esc(metin)}</span><button data-yenile>${T('Yeniden dene', 'Try again')}</button>`;
  }
  function hazirla(v){
    v.byId = new Map(v.items.map((u) => [u.id, u]));
    v.karisik = karisikSira(v.items.slice());
    return v;
  }

  // ── süzme ──
  function suz(){
    const q = katla(durum.ara).split(/\s+/).filter(Boolean);
    const mn = Number(durum.min) || 0, mx = Number(durum.max) || Infinity;
    let l = (durum.sira === 'karisik' ? V.karisik : V.items).filter((u) =>
      (durum.bolum === 'tumu' || tur(u) === durum.bolum) &&
      (!durum.markalar.size || durum.markalar.has(u.marka)) &&
      u.fiyat >= mn && u.fiyat <= mx &&
      (!durum.cins || u.cins === durum.cins || u.cins === 'Unisex') &&
      (!durum.indirimli || u.indirim > 0) &&
      (!q.length || q.every((w) => katla(`${u.marka} ${u.ad} ${u.model} ${(u.ozellik || []).join(' ')} ${u.satici}`).includes(w))));
    if(durum.sira === 'ucuz') l = l.slice().sort((a, b) => a.fiyat - b.fiyat);
    if(durum.sira === 'pahali') l = l.slice().sort((a, b) => b.fiyat - a.fiyat);
    if(durum.sira === 'indirim') l = l.slice().sort((a, b) => b.indirim - a.indirim);
    return l;
  }
  const filtreSayisi = () => durum.markalar.size + (durum.min || durum.max ? 1 : 0) + (durum.cins ? 1 : 0) + (durum.indirimli ? 1 : 0) + (durum.sira !== 'karisik' ? 1 : 0);

  // ── Saatin Fırsatı: indirimlilerden saate göre biri (saat başı değişir) ──
  function saatinFirsati(){
    const c = V.items.filter((u) => u.indirim >= 10 && u.eski && (durum.bolum === 'tumu' || tur(u) === durum.bolum)).sort((a, b) => b.indirim - a.indirim).slice(0, 48);
    if(!c.length) return null;
    return c[Math.floor(Date.now() / 3600000) % c.length];
  }

  // ── ürün görseli: satıcı fotoğrafı kullanılmaz (izin kaydımız yok); kendi 3B modellerimiz (urunler/), modeli olmayan üründe marka renginde simge ──
  // çizim ürünün adına göre: yüzük, tespih, çakmak kayış gibi; güneş gözlüğü saat gibi görünmesin. Adından anlaşılmayan aksesuar hediye kutusu
  const cins = (u) => { const a = katla(u.ad), t = tur(u), var_ = (r) => r.test(a);
    if(var_(/gozlu[kg]/)) return 'gozluk'; if(var_(/kol saat/)) return t === 'akilli' ? t : 'saat';
    if(var_(/(cep|kostek\w*) saat/)) return 'cep'; if(var_(/(masa|duvar|calar) saat/)) return 'masa';
    if(var_(/yuzu[kg]/)) return 'yuzuk'; if(var_(/bilekli[kg]|bilezi[kg]|kunye/)) return 'bileklik'; if(var_(/tes[bp]ih/)) return 'tespih'; if(var_(/kol dugme/)) return 'dugme'; if(var_(/kalem/)) return 'kalem';
    if(var_(/kilif|cuzdan|tisort|t-?shirt|sapka|cakmak (gaz|tas)|fitil|benzin/)) return 'aksesuar'; if(var_(/cakmak/) || u.marka === 'Zippo') return 'cakmak';
    return t === 'kulup' && var_(/saat/) ? 'saat' : t; };
  // ürünün 3B görseli: adında ve özelliklerinde yazana göre. Yazmayan kol saatinde sade üç modelden biri; uyan model yoksa '' (simge görünür)
  const gorsel = (u) => { const c = cins(u), a = katla([u.ad, ...(u.ozellik || [])].join(' ')), var_ = (r) => r.test(a);
    if(c === 'saat'){
      if(var_(/hasir|orgu|mesh/)) return 'saat-hasir'; if(var_(/\bderi\b/)) return var_(/siyah/) ? 'saat-klasik' : 'saat-deri'; if(var_(/klasik/)) return 'saat-klasik';
      if(var_(/\bspor|sportif|dijital|silikon|kaucuk|titanyum/)) return 'saat-spor'; if(var_(/takvim|\b(sari|altin|gold)\b/)) return 'saat-takvim'; if(var_(/celik/)) return 'saat-celik';
      let h = 7; for(const x of u.id || u.ad || '') h = (h * 31 + x.charCodeAt(0)) >>> 0; return ['saat-celik', 'saat-klasik', 'saat-spor'][h % 3]; }
    if(c === 'bileklik') return var_(/kunye/) ? 'kunye' : var_(/\b(deri|ip)\b|makrome|orgu|paracord|halat/) && !var_(/celik|gumus|altin/) ? 'bileklik-deri' : var_(/dogal ?tas|silikon|lastik|boncuk/) ? '' : 'bileklik-gumus';
    if(c === 'yuzuk') return var_(/tasli|\btas\b|pirlanta|oniks|akik|zirkon|safir|yakut|zumrut|turkuaz|kehribar|ametist|gozu/) ? 'yuzuk-tasli' : 'yuzuk';
    if(c === 'aksesuar') return var_(/kilif|cuzdan/) ? 'kilif' : 'hediye';
    return { akilli: 'akilli', gozluk: 'gozluk', cep: 'cep-saati', masa: 'masa-saati', tespih: 'tespih', cakmak: 'cakmak', dugme: 'kol-dugmesi', kalem: 'kalem' }[c] || ''; };
  const acilmayan = new Set();   // dosyası açılmayan görsel: yerine simge
  function simge(u){
    const g = gorsel(u);
    return g && !acilmayan.has(g) ? `<img class="simge" src="urunler/${g}.webp" alt="" width="640" height="640" loading="lazy" decoding="async" draggable="false" data-g3="${g}" data-u="${esc(u.id)}">` : cizim(u);
  }
  document.addEventListener('error', (e) => { const i = e.target, id = i.dataset?.u; if(!i.matches?.('img.simge')) return;
    acilmayan.add(i.dataset.g3); const u = V?.byId.get(id) || (takip[id] && { ...takip[id], id }); if(u) i.outerHTML = cizim(u); }, true);
  function cizim(u){
    const c = renk(u.marka); let h = 7; for(const x of u.id || u.ad || '') h = (h * 31 + x.charCodeAt(0)) >>> 0;
    const kol = (aci, boy, en) => { const r = aci * Math.PI / 180; return `<path d="M60 60L${(60 + Math.sin(r) * boy).toFixed(1)} ${(60 - Math.cos(r) * boy).toFixed(1)}" stroke="#173b40" stroke-width="${en}" stroke-linecap="round"/>`; };
    const kayis = `<path d="M44 36l4-30h24l4 30zM44 84l4 30h24l4-30z" fill="${c}"/>`;
    const CIZ = {
      saat: () => `${kayis}<circle cx="60" cy="60" r="33" fill="#fffdf8" stroke="#173b40" stroke-width="6"/><rect x="95" y="55" width="6" height="10" rx="2" fill="#173b40"/>${[0, 90, 180, 270].map((d) => `<path d="M60 34v6" stroke="${c}" stroke-width="4" stroke-linecap="round" transform="rotate(${d} 60 60)"/>`).join('')}${kol(h % 12 * 30 + (h >> 4) % 12 * 2.5, 13, 5)}${kol((h >> 4) % 12 * 30, 20, 3.5)}<circle cx="60" cy="60" r="3.5" fill="#ed713c"/>`,
      akilli: () => `${kayis}<rect x="32" y="28" width="56" height="64" rx="15" fill="#123036" stroke="#173b40" stroke-width="5"/><circle cx="60" cy="60" r="18" fill="none" stroke="#ffffff30" stroke-width="6"/><path d="M60 42a18 18 0 1 1-17 12" fill="none" stroke="#ffd23f" stroke-width="6" stroke-linecap="round"/>`,
      gozluk: () => `<path d="M12 50l8-10h20M108 50l-8-10H80" fill="none" stroke="#173b40" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path d="M14 50h40v12a18 18 0 0 1-18 18h-4a18 18 0 0 1-18-18zM66 50h40v12a18 18 0 0 1-18 18h-4a18 18 0 0 1-18-18z" fill="${c}" stroke="#173b40" stroke-width="5" stroke-linejoin="round"/><path d="M54 56q6-6 12 0" fill="none" stroke="#173b40" stroke-width="5"/><path d="M24 58l8 12M76 58l8 12" stroke="#ffffff80" stroke-width="4" stroke-linecap="round"/>`,
      cep: () => `<circle cx="60" cy="18" r="9" fill="none" stroke="#173b40" stroke-width="5"/><rect x="53" y="24" width="14" height="12" rx="3" fill="${c}" stroke="#173b40" stroke-width="4"/><circle cx="60" cy="72" r="37" fill="#fffdf8" stroke="${c}" stroke-width="9"/><circle cx="60" cy="72" r="41" fill="none" stroke="#173b40" stroke-width="4"/><path d="M60 46v6M60 92v6M34 72h6M80 72h6" stroke="${c}" stroke-width="5" stroke-linecap="round"/><path d="M60 72V54M60 72l13 8" stroke="#173b40" stroke-width="5" stroke-linecap="round"/><circle cx="60" cy="72" r="4" fill="#ed713c"/>`,
      masa: () => `<path d="M32 100l-8 12M88 100l8 12" stroke="#173b40" stroke-width="7" stroke-linecap="round"/><rect x="16" y="14" width="88" height="88" rx="18" fill="${c}" stroke="#173b40" stroke-width="5"/><circle cx="60" cy="58" r="33" fill="#fffdf8" stroke="#173b40" stroke-width="4"/><path d="M60 32v6M60 78v6M34 58h6M80 58h6" stroke="${c}" stroke-width="5" stroke-linecap="round"/><path d="M60 58V40M60 58l13 8" stroke="#173b40" stroke-width="5" stroke-linecap="round"/><circle cx="60" cy="58" r="4" fill="#ed713c"/>`,
      yuzuk: () => `<circle cx="60" cy="74" r="32" fill="none" stroke="#173b40" stroke-width="15"/><circle cx="60" cy="74" r="32" fill="none" stroke="#d9a441" stroke-width="8"/><path d="M42 26h36l10 13-28 26-28-26z" fill="${c}" stroke="#173b40" stroke-width="5" stroke-linejoin="round"/><path d="M32 39h56M52 39l8 24 8-24" fill="none" stroke="#ffffff80" stroke-width="2.5"/>`,
      bileklik: () => `<ellipse cx="60" cy="62" rx="46" ry="32" fill="none" stroke="#173b40" stroke-width="16"/><ellipse cx="60" cy="62" rx="46" ry="32" fill="none" stroke="${c}" stroke-width="9"/><rect x="40" y="82" width="40" height="22" rx="6" fill="#fffdf8" stroke="#173b40" stroke-width="5"/><path d="M50 93h20" stroke="#ed713c" stroke-width="4" stroke-linecap="round"/>`,
      tespih: () => `${Array.from({ length: 19 }, (_, i) => { const a = (i + .5) / 19 * 2 * Math.PI; return `<circle cx="${(60 + Math.sin(a) * 38).toFixed(1)}" cy="${(46 + Math.cos(a) * 36).toFixed(1)}" r="6" fill="${c}" stroke="#173b40" stroke-width="2"/>`; }).join('')}<rect x="56" y="82" width="8" height="14" rx="4" fill="#d9a441" stroke="#173b40" stroke-width="2"/><path d="M60 96v18M55 97l-3 16M65 97l3 16" stroke="#173b40" stroke-width="3" stroke-linecap="round"/>`,
      cakmak: () => `<path d="M60 6c12 13 14 20 7 28a10 10 0 0 1-15-1C46 24 57 20 60 6z" fill="#ed713c" stroke="#173b40" stroke-width="3"/><rect x="42" y="38" width="36" height="18" fill="#dfe6e4" stroke="#173b40" stroke-width="5" stroke-linejoin="round"/><path d="M51 47h1M60 47h1M69 47h1" stroke="#173b40" stroke-width="5" stroke-linecap="round"/><rect x="34" y="56" width="52" height="56" rx="7" fill="${c}" stroke="#173b40" stroke-width="5"/><path d="M45 68v32" stroke="#ffffff80" stroke-width="4" stroke-linecap="round"/>`,
      dugme: () => `${[[36, 44], [84, 76]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="26" fill="#d9a441" stroke="#173b40" stroke-width="5"/><circle cx="${x}" cy="${y}" r="15" fill="${c}"/>`).join('')}`,
      kalem: () => `<g transform="rotate(38 60 60)"><rect x="50" y="6" width="20" height="72" rx="6" fill="${c}" stroke="#173b40" stroke-width="5"/><path d="M50 78h20l-10 32z" fill="#dfe6e4" stroke="#173b40" stroke-width="5" stroke-linejoin="round"/><path d="M50 46h20" stroke="#d9a441" stroke-width="6"/><path d="M75 14v30" stroke="#173b40" stroke-width="5" stroke-linecap="round"/></g>`,
      aksesuar: () => `<rect x="18" y="50" width="84" height="58" rx="8" fill="${c}" stroke="#173b40" stroke-width="5"/><rect x="12" y="34" width="96" height="22" rx="6" fill="#fffdf8" stroke="#173b40" stroke-width="5"/><path d="M60 34v74" stroke="#d9a441" stroke-width="9"/><path d="M60 32c-8-22-32-20-28-6 2 7 16 8 28 6 12 2 26 1 28-6 4-14-20-16-28 6z" fill="none" stroke="#d9a441" stroke-width="6" stroke-linejoin="round"/>`,
      kulup: () => `<path d="M60 8l42 14v32c0 28-18 46-42 58-24-12-42-30-42-58V22z" fill="${c}" stroke="#173b40" stroke-width="5" stroke-linejoin="round"/><circle cx="60" cy="56" r="20" fill="#fffdf8"/>${kol(300, 9, 4)}${kol(60, 14, 3)}`,
    };
    return `<svg class="simge" viewBox="0 0 120 120" aria-hidden="true">${CIZ[cins(u)]()}</svg>`;
  }

  function kartHTML(u){
    const on = takip[u.id] ? ' on' : '';
    return `<article class="kart" tabindex="0" data-id="${esc(u.id)}" style="--bc:${renk(u.marka)}">
      <div class="k-img">${u.indirim > 0 ? `<span class="rozet">${yuz(u.indirim)}</span>` : ''}<button class="kalp${on}" data-kalp="${esc(u.id)}" aria-label="${T('Takibe al', 'Follow')}">♥</button>${simge(u)}</div>
      <div class="k-in"><div class="k-m" lang="tr">${esc(u.marka.toUpperCase())}</div><div class="k-ad" lang="tr">${esc(u.ad)}</div>
      <div class="k-fy">${tl(u.fiyat)}${u.eski ? `<s>${tl(u.eski)}</s>` : ''}</div><div class="k-st" lang="tr">${esc(u.satici)}</div></div></article>`;
  }

  // ── ekranlar ──
  const TEMSILI = () => `<p class="not">${T('Görseller temsilîdir; ürünün fotoğrafı satıcının sitesinde', "Images are illustrative; the real photo is on the shop's site")}</p>`;
  function vitrin(){
    const say = Object.create(null); V.items.forEach((u) => { say[tur(u)] = (say[tur(u)] || 0) + 1; });
    const l = suz(), fs = filtreSayisi(), f = durum.ara || fs || durum.bolum !== 'tumu' ? null : saatinFirsati();
    const etk = [...durum.markalar].map((m) => `<span lang="tr">${esc(m)}<i data-markasil="${esc(m)}">✕</i></span>`).join('');
    $('#ekran').innerHTML = `
      <div class="bolum">${BOLUM.filter(([k]) => k === 'tumu' || say[k]).map(([k, ad]) => `<button data-bolum="${k}" class="${durum.bolum === k ? 'on' : ''}">${ad}<em>${k === 'tumu' ? V.items.length : say[k]}</em></button>`).join('')}</div>
      <div class="arac"><label class="ara">🔎<input id="ara" type="search" placeholder="${T('Marka, model, satıcı ara', 'Search brand, model, shop')}" value="${esc(durum.ara)}" enterkeyhint="search"></label>
        <button class="btn sec" id="filtreAc">${T('Filtre', 'Filter')}${fs ? ` <b>${fs}</b>` : ''}</button></div>
      ${etk ? `<div class="etiketler">${etk}</div>` : ''}
      ${TEMSILI()}
      ${f ? `<div class="firsat" tabindex="0" data-id="${esc(f.id)}"><div class="f-img">${simge(f)}</div><div class="f-in"><span class="kick">⏰ ${T('SAATİN FIRSATI', 'DEAL OF THE HOUR')}</span><h3 lang="tr">${esc(f.marka)} · ${esc(f.ad)}</h3><div class="f-fy">${tl(f.fiyat)}<s>${tl(f.eski)}</s></div></div></div>` : ''}
      ${l.length ? `<div class="grid">${l.slice(0, durum.goster).map(kartHTML).join('')}</div>
        ${l.length > durum.goster ? `<button class="btn sec daha" id="daha">${T(`Daha fazla göster (${NF.format(l.length - durum.goster)} ürün daha)`, `Show more (${NF.format(l.length - durum.goster)} more)`)}</button>` : ''}`
        : `<div class="bos"><b>${T('Bu süzgeçte ürün yok', 'Nothing matches this filter')}</b>${T('Filtreleri gevşetmeyi ya da başka bir arama yapmayı dene.', 'Try loosening the filters or searching for something else.')}</div>`}`;
    const a = $('#ara');
    a.addEventListener('input', () => { durum.ara = a.value; durum.goster = SAYFA; clearTimeout(a._t); a._t = setTimeout(() => { const p = a.selectionStart; vitrin(); const b = $('#ara'); b.focus(); b.setSelectionRange(p, p); }, 250); });
  }

  function takipEkrani(){
    const ids = Object.keys(takip);
    const satirlar = ids.map((id) => { const t = takip[id], u = V.byId.get(id);
      const fark = u ? u.fiyat - t.fiyat : null;
      const durumYazi = !u ? `<small class="yok">${T('Vitrinde şu an yok', 'Not listed right now')}</small>` : fark < -0.5 ? `<small class="dustu">▼ ${T(`${tl(-fark)} düştü`, `down ${tl(-fark)}`)}</small>` : fark > 0.5 ? `<small class="artti">▲ ${T(`${tl(fark)} arttı`, `up ${tl(fark)}`)}</small>` : `<small class="yok">${T('Fiyat aynı', 'Same price')}</small>`;
      return `<div class="satir" tabindex="0" data-id="${esc(id)}" style="--bc:${renk(t.marka)}">${simge(u || { ...t, id })}<div class="s-in"><b lang="tr">${esc(t.marka.toUpperCase())}</b><span lang="tr">${esc(t.ad)}</span>${durumYazi}</div>
        <div class="s-fy">${u ? tl(u.fiyat) : '—'}<br><small class="yok" style="font:700 11px 'DM Sans'">${T('eklerken', 'when added')} ${tl(t.fiyat)}</small></div></div>`; }).join('');
    $('#ekran').innerHTML = `<div class="ara-baslik">${T(`TAKİP LİSTEN · ${ids.length} ÜRÜN`, `YOUR LIST · ${ids.length} ITEM${ids.length === 1 ? '' : 'S'}`)}</div>
      ${ids.length ? `${TEMSILI()}<div class="liste">${satirlar}</div>` : `<div class="bos"><b>${T('Henüz takip ettiğin ürün yok', 'You are not following anything yet')}</b>${T('Vitrinde beğendiğin ürünün ♥ simgesine dokun.', 'Tap the ♥ on an item you like.')} ${LN ? T('Fiyatı düşünce uygulama sana haber verir.', 'The app lets you know when its price drops.') : T('Fiyatı düşerse uygulamayı açtığında söyler.', 'If its price drops, the app tells you when you open it.')}</div>`}
      <div class="bilgi-kutu"><h4>🔔 ${T('Fiyat düşünce haber', 'Price drop alerts')}</h4><p>${T(`Uygulama her açıldığında ve vitrin yenilendiğinde takip ettiğin ürünlerin fiyatına bakar; düşen olursa ${LN ? 'bildirim gönderir' : 'ekranda söyler'}.`, `Whenever the app opens or the list refreshes, it checks the prices of the items you follow and ${LN ? 'sends a notification' : 'tells you on screen'} if one drops.`)}</p></div>`;
  }

  function koseEkrani(){
    const KB = ['🧭 KOLEKSİYONER KÖŞESİ', '🎖️ USTA KÖŞESİ', '💎 PRESTİJ KÖŞESİ', '🎰 RULET SAAT'], KE = ["🧭 COLLECTOR'S CORNER", "🎖️ MASTERS' CORNER", '💎 PRESTIGE CORNER', '🎰 ROULETTE WATCH'], ad = (e) => EN && KB.includes(e) ? KE[KB.indexOf(e)] : e;
    // İngilizcesi kose.json'da kaydın "en" alanında; yoksa Türkçesi görünür ve lang="tr" kalır
    const kart = (k, et) => { const y = EN && yazi(k.en?.metin) ? k.en : k, l = EN && y === k ? ' lang="tr"' : ''; return `<div class="kose"><span class="kick">${esc(ad(k.etiket || et))}</span><h3${l}>${esc(y.ad || k.ad)}</h3><div class="alt"${l}>${esc(y.alt || '')}</div><p${l}>${esc(y.metin)}</p><small>${T('Kaynak', 'Source')}: ${esc(k.kaynak)} · ${T('tanıtımdır, satış bizde değil', 'for information only, we do not sell')}</small></div>`; };
    const bolum = (l, i) => l.length ? `<div class="ara-baslik">${ad(KB[i])}</div>${l.map((k) => kart(k, KB[i])).join('')}` : '';
    $('#ekran').innerHTML = bolum(KOSE.koleksiyon, 0) + bolum(KOSE.ustalar, 1);
  }

  function bilgiEkrani(){
    const sat = Object.create(null); V.items.forEach((u) => { sat[u.satici] = (sat[u.satici] || 0) + 1; });
    const mk = Object.create(null); V.items.forEach((u) => { mk[u.marka] = (mk[u.marka] || 0) + 1; });
    const kutu = (b, ic) => `<div class="bilgi-kutu"><h4>${b}</h4>${ic}</div>`, ul = (l) => `<ul>${l.map((x) => `<li>${x}</li>`).join('')}</ul>`;
    const saticilar = `<span lang="tr">${Object.entries(sat).sort((a, b) => b[1] - a[1]).map(([s, n]) => `${esc(s)} (${n})`).join(' · ')}</span>`, say = [NF.format(V.items.length), Object.keys(mk).length, Object.keys(sat).length], an = esc(tarih(V.checkedAt));
    $('#ekran').innerHTML = (EN ? [
      kutu('What is Saat Vitrini?', `<p>A showcase that brings together, in one place, the watches, accessories and club products sold in Türkiye by the brands' own shops and by established watch retailers.</p>
        <p><b>We do not sell anything.</b> The "Open on the shop's site" button on each item takes you to that shop's own page; price and stock are the ones on the shop's site, and the time of the last check is shown on the item.</p><p>Product names come from the shops, so they are in Turkish.</p>`),
      kutu('The showcase right now', `<p>${say[0]} items · ${say[1]} brands · ${say[2]} shops<br>Last update: ${an} (Türkiye time)</p><p><b>Shops:</b> ${saticilar}</p>`),
      kutu('Our rules', ul(["Only the brands' own shops and established retailers; no marketplaces.", "We respect each site's robots.txt.", "Shop photos are not used; items are shown with our own 3D images, the photo is on the shop's site.", 'No personal data is collected; your list is kept only on your device.'])),
      kutu('Fonts and images', '<p>DM Sans, Barlow Condensed and Pacifico are used under the SIL Open Font License 1.1. <button class="bag" data-lisans>Copyright lines and licence text</button></p><p>Product images: Mr. Anduv! 3D models, made in Blender; they stand for the type of item, not the exact item. Icons and app icon: drawn by Mr. Anduv!</p>'),
    ] : [
      kutu('Saat Vitrini nedir?', `<p>Türkiye'de markaların kendi mağazalarında ve kurumsal saatçilerde satılan saatleri, aksesuarları ve kulüp ürünlerini tek yerde gösteren bir vitrin.</p>
        <p><b>Satış bizde değil.</b> Her ürünün "Satıcının sitesinde aç" düğmesi seni o satıcının kendi sayfasına götürür; fiyat ve stok satıcının sitesindekidir, son kontrol zamanı kartta yazar.</p>`),
      kutu('Vitrin şu an', `<p>${say[0]} ürün · ${say[1]} marka · ${say[2]} satıcı<br>Son güncelleme: ${an}</p><p><b>Satıcılar:</b> ${saticilar}</p>`),
      kutu('Kurallarımız', ul(['Yalnız markaların kendi mağazaları ve kurumsal satıcılar; pazar yerleri yok.', 'Sitelerin robots.txt kurallarına uyulur.', 'Satıcıların fotoğrafları kullanılmaz; ürünler kendi 3B görsellerimizle gösterilir, fotoğraf satıcının sitesindedir.', 'Kişisel verin toplanmaz; takip listen yalnız cihazında tutulur.'])),
      kutu('Yazı tipleri ve görseller', '<p>DM Sans, Barlow Condensed ve Pacifico, SIL Open Font License 1.1 ile kullanılır. <button class="bag" data-lisans>Telif satırları ve lisans metni</button></p><p>Ürün görselleri: Mr. Anduv! 3B modelleri, Blender ile yapıldı; ürünün kendisini değil türünü gösterir. Simgeler ve uygulama simgesi: Mr. Anduv! çizimi.</p>'),
    ]).join('') + `<div class="bilgi-kutu" style="text-align:center"><span class="imza" style="color:var(--ink);max-width:none;font-size:13px">${T('Bir', 'A')} <b style="display:inline;font-size:20px;color:var(--turuncu)">Mr. Anduv!</b> ${T('yapımıdır.', 'production.')}</span></div>`;
  }

  function goster(){
    document.querySelectorAll('#tabbar button').forEach((b) => b.classList.toggle('on', b.dataset.s === durum.ekran));
    if(!V) return;   // veri gelmeden sekmeye dokunuldu: ciz() gelince seçilen sekmeyi kurar
    ({ vitrin, takip: takipEkrani, kose: koseEkrani, bilgi: bilgiEkrani })[durum.ekran]();
    const n = Object.keys(takip).length, b = $('#takipSay'); b.hidden = !n; b.textContent = n;
  }

  // ── detay ──
  function detay(id){
    const u = V.byId.get(id); if(!u) return;
    const ayni = V.items.filter((x) => x.marka === u.marka).map((x) => x.fiyat);
    const satirlar = [u.cins && [T('Kullanım', 'For'), KIM[u.cins] || u.cins], [T('Satıcı', 'Shop'), `${u.satici} · ${u.site}`, 1], [T('Stok', 'Stock'), u.stok ? T('Satıcıda var', 'In stock at the shop') : T('Satıcıda tükendi', 'Sold out at the shop')],
      ayni.length > 1 && [T(`${u.marka} vitrinde`, `${u.marka} listed here`), `${ayni.length} ${T('ürün', 'items')} · ${tl(Math.min(...ayni))} – ${tl(Math.max(...ayni))}`]].filter(Boolean);
    sheet(`<div class="s-bas"><h2 lang="tr">${esc(u.marka)}</h2><button data-kapat aria-label="${T('Kapat', 'Close')}">✕</button></div>
      <div class="d-foto">${simge(u)}<small>${T('Temsilî görsel · ürünün fotoğrafı satıcının sitesinde', "Illustrative image · the real photo is on the shop's site")}</small></div>
      <div class="d-in" style="--bc:${renk(u.marka)}"><span class="marka" lang="tr">${esc(u.marka.toUpperCase())}</span><h3 lang="tr">${esc(u.ad)}</h3>
        <div class="cips" lang="tr">${u.model ? `<span class="k">${esc(u.model)}</span>` : ''}${(u.ozellik || []).map((x) => `<span>${esc(x)}</span>`).join('')}</div>
        <div class="tablo">${satirlar.map(([a, b, veri]) => `<div><span>${esc(a)}</span><b${veri ? ' lang="tr"' : ''}>${esc(b)}</b></div>`).join('')}</div>
        <div class="sonfiyat"><span class="kick">${T('SON FİYAT', 'LATEST PRICE')}</span><span class="damga">${T('VİTRİNDE', 'LISTED')}</span><div class="sf">${tl(u.fiyat)}${u.eski ? `<s>${tl(u.eski)}</s>` : ''}</div><small>${T(`Fiyat ${esc(u.satici)} sitesinden · ${esc(tarih(V.checkedAt))} itibarıyla · değişmiş olabilir`, `Price from the ${esc(u.satici)} site · as of ${esc(tarih(V.checkedAt))} · may have changed`)}</small></div>
        <div class="d-btn"><button class="btn tur" data-git="${esc(u.url)}">${T('Satıcının sitesinde aç', "Open on the shop's site")} ↗</button><button class="btn sec" data-kalp="${esc(u.id)}">${takip[u.id] ? T('♥ Takipte', '♥ Following') : T('♡ Takip et', '♡ Follow')}</button></div>
        <p class="not">${T('Satış bizde değil · fiyat ve stok satıcının sitesinde', "We do not sell · price and stock are on the shop's site")}</p></div>`);
  }

  function filtre(){
    const markalar = Object.create(null); V.items.filter((u) => durum.bolum === 'tumu' || tur(u) === durum.bolum).forEach((u) => { markalar[u.marka] = (markalar[u.marka] || 0) + 1; });
    const sec = (ad, deger, aktif) => `<button data-${ad}="${esc(deger)}" class="${aktif ? 'on' : ''}">`;
    sheet(`<div class="s-bas"><h2>${T('Filtre', 'Filter')}</h2><button data-kapat aria-label="${T('Kapat', 'Close')}">✕</button></div>
      <div class="f-grup"><h4>${T('SIRALAMA', 'SORT BY')}</h4><div class="secenek">${[['karisik',T('Karışık','Mixed')],['ucuz',T('Önce uygun','Lowest price')],['pahali',T('Önce pahalı','Highest price')],['indirim',T('En çok indirim','Biggest discount')]].map(([k, a]) => sec('sira', k, durum.sira === k) + a + '</button>').join('')}</div></div>
      <div class="f-grup"><h4>${T('FİYAT (₺)', 'PRICE (₺)')}</h4><div class="aralik"><input id="fMin" inputmode="numeric" placeholder="${T('en az', 'min')}" value="${esc(durum.min)}"> – <input id="fMax" inputmode="numeric" placeholder="${T('en çok', 'max')}" value="${esc(durum.max)}"></div>
        <div class="secenek" style="margin-top:8px">${[[0,2000],[2000,5000],[5000,15000],[15000,'']].map(([a, b]) => `<button data-aralik="${a}-${b}">${b ? `${NF.format(a)}–${NF.format(b)}` : `${NF.format(a)}+`}</button>`).join('')}</div></div>
      <div class="f-grup"><h4>${T('KİM İÇİN', 'FOR')}</h4><div class="secenek">${[['',T('Hepsi','Everyone')],['Erkek',KIM['Erkek']],['Kadın',KIM['Kadın']]].map(([k, a]) => sec('cins', k, durum.cins === k) + a + '</button>').join('')}${sec('indirimli', 1, durum.indirimli)}${T('Yalnız indirimli', 'On sale only')}</button></div></div>
      <div class="f-grup"><h4>${T('MARKA', 'BRAND')}</h4><div class="secenek" lang="tr">${Object.entries(markalar).sort((a, b) => b[1] - a[1]).map(([m, n]) => sec('marka', m, durum.markalar.has(m)) + `${esc(m)}<em>${n}</em></button>`).join('')}</div></div>
      <div class="f-alt"><button class="btn sec" id="fTemizle">${T('Temizle', 'Clear')}</button><button class="btn" id="fUygula">${T('Göster', 'Show')}</button></div>`);
  }

  // yazı tipi lisansı uygulamanın içinde durur (OFL: metin yazı tipiyle birlikte dağıtılır)
  async function lisans(){
    let m = ''; try { m = await (await fetch('fonts/OFL.txt')).text(); } catch(e){}
    sheet(`<div class="s-bas"><h2>${T('Yazı tipi lisansı', 'Font licence')}</h2><button data-kapat aria-label="${T('Kapat', 'Close')}">✕</button></div><pre class="lisans">${esc(m || T('Lisans metni açılamadı', 'The licence text could not be opened') + ': https://openfontlicense.org')}</pre>`);
  }

  function sheet(html){ $('#sheetIn').innerHTML = html; $('#sheet').hidden = false; $('#sheetIn').scrollTop = 0; }
  function kapat(){ $('#sheet').hidden = true; $('#sheetIn').innerHTML = ''; }
  function toast(m){ const t = $('#toast'); t.textContent = m; t.hidden = false; clearTimeout(t._t); t._t = setTimeout(() => (t.hidden = true), 2200); }

  async function kalp(id){
    const u = V.byId.get(id); if(!u) return;
    if(takip[id]){ delete takip[id]; toast(T('Takipten çıkarıldı', 'Removed from your list')); }
    else { takip[id] = { fiyat: u.fiyat, t: Date.now(), ad: u.ad, marka: u.marka, tur: tur(u) }; toast(LN ? T('Takibe alındı · fiyatı düşünce haber vereceğiz', "Following · we'll tell you when the price drops") : T('Takibe alındı', 'Following')); bildirimIzni(); }
    await kayit.koy('takip', takip);
  }

  // ── fiyat düşüş bildirimi ──
  const LN = window.Capacitor?.Plugins?.LocalNotifications;
  async function bildirimIzni(){ try { if(LN){ const p = await LN.checkPermissions(); if(p.display !== 'granted') await LN.requestPermissions(); } } catch(e){} }
  async function dususKontrol(){
    const haber = Object.assign(Object.create(null), await kayit.al('haber', {}));       // aynı düşüş için iki kez bildirim gönderme
    const dusen = [];
    for(const [id, t] of Object.entries(takip)){ const u = V.byId.get(id);
      if(u && u.fiyat < t.fiyat - 0.5 && (!haber[id] || u.fiyat < haber[id] - 0.5)){ dusen.push(u); haber[id] = u.fiyat; } }
    if(!dusen.length) return;
    await kayit.koy('haber', haber);
    const metin = dusen.length === 1 ? `${dusen[0].marka} · ${dusen[0].ad}: ${tl(dusen[0].fiyat)}` : T(`${dusen.length} takip ettiğin üründe fiyat düştü`, `The price dropped on ${dusen.length} items you follow`);
    try { if(LN) await LN.schedule({ notifications: [{ id: Date.now() % 2147483647, title: T('▼ Fiyat düştü', '▼ Price drop'), body: metin }] }); } catch(e){}
    toast('▼ ' + metin);
  }

  // ── olaylar ──
  document.addEventListener('click', async (e) => {
    const t = e.target.closest('button, .kart, .firsat, .satir, [data-kapat], [data-markasil]'); if(!t) return;
    const d = t.dataset;
    if('kapat' in d){ kapat(); return; }
    if('yenile' in d){ t.disabled = true; t.textContent = T('Deneniyor…', 'Trying…'); await yenile(); return; }
    if(d.kalp){ e.stopPropagation(); await kalp(d.kalp); const acik = !$('#sheet').hidden; goster(); if(acik) detay(d.kalp); return; }
    if('lisans' in d){ lisans(); return; }
    if(d.git){ if(https(d.git)) window.open(d.git, '_blank', 'noopener'); return; }   // satıcının sitesi telefonun kendi tarayıcısında açılır (uygulama içi tarayıcı yok)
    if(d.markasil){ durum.markalar.delete(d.markasil); durum.goster = SAYFA; goster(); return; }
    if(d.s){ durum.ekran = d.s; window.scrollTo(0, 0); goster(); return; }
    if(d.bolum){ durum.bolum = d.bolum; durum.markalar.clear(); durum.goster = SAYFA; goster(); return; }
    if(t.id === 'daha'){ durum.goster += SAYFA * 2; goster(); return; }
    if(t.id === 'filtreAc'){ filtre(); return; }
    if(d.sira){ durum.sira = d.sira; filtre(); return; }
    if(d.cins !== undefined && t.closest('.f-grup')){ durum.cins = d.cins; filtre(); return; }
    if(d.indirimli){ durum.indirimli = !durum.indirimli; filtre(); return; }
    if(d.marka){ durum.markalar.has(d.marka) ? durum.markalar.delete(d.marka) : durum.markalar.add(d.marka); filtre(); return; }
    if(d.aralik){ const [a, b] = d.aralik.split('-'); durum.min = a === '0' ? '' : a; durum.max = b; filtre(); return; }
    if(t.id === 'fTemizle'){ Object.assign(durum, { markalar: new Set(), min: '', max: '', cins: '', indirimli: false, sira: 'karisik' }); filtre(); return; }
    if(t.id === 'fUygula'){ durum.min = $('#fMin').value.replace(/\D/g, ''); durum.max = $('#fMax').value.replace(/\D/g, ''); durum.goster = SAYFA; kapat(); goster(); window.scrollTo(0, 0); return; }
    if(d.id){ detay(d.id); }
  });
  document.addEventListener('change', (e) => { if(e.target.id === 'fMin') durum.min = e.target.value.replace(/\D/g, ''); if(e.target.id === 'fMax') durum.max = e.target.value.replace(/\D/g, ''); });

  // ── klavye: Esc pencereyi kapatır; Tab ile gelinen kart Enter / Boşluk ile açılır ──
  document.addEventListener('keydown', (e) => {
    if(e.key === 'Escape' && !$('#sheet').hidden){ e.preventDefault(); kapat(); return; }
    if((e.key === 'Enter' || e.key === ' ') && e.target.matches?.('.kart, .firsat, .satir')){ e.preventDefault(); detay(e.target.dataset.id); }
  });

  // ── açılış ──
  // Sırayla denenir: internetteki veri, cihazdaki kayıt, uygulamayla gelen dosya. Çizilemeyen veri atlanır; cihaza yalnız çizilebilen yazılır
  async function yenile(){
    const once = V, onceG = guncel; let oldu = false;
    for(const [al, ag] of [[() => zamanli(VERI_URL, 12000), true], [() => kayit.al('vitrin', null), false], [() => zamanli('data/vitrin.json', 15000), false]]){
      try { const v = temiz(await al()); if(!v) continue; guncel = ag; V = hazirla({ ...v }); ciz(); oldu = true; if(ag) kayit.koy('vitrin', v); break; }
      catch(e){ V = once; guncel = onceG; }
    }
    if(!oldu){ if(!V) return; ciz(); }
    dususKontrol();
  }
  function ciz(){
    $('#hAlt').textContent = `${NF.format(V.items.length)} ${T('ürün', 'items')} · ${taze() ? T('güncel', 'updated') : T('eski veri', 'old data')}: ${tarih(V.checkedAt)}`;
    agNotu();
    if($('#sheet').hidden) goster();
  }
  (async () => {
    takip = Object.assign(Object.create(null), await kayit.al('takip', {}));
    try { KOSE = await zamanli('data/kose.json', 8000); } catch(e){}
    await yenile();
    document.addEventListener('visibilitychange', () => { if(!document.hidden) yenile(); });
    window.addEventListener('online', yenile);
    window.Capacitor?.Plugins?.App?.addListener?.('resume', yenile);
  })();
})();
