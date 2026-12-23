// Deneme ekranı: telefondan okunan ham değerler, Sağlık / Health Connect ile karşılaştırmak için.
// Hiçbir değer kaydedilmez, gönderilmez. "Kopyala" yalnız kullanıcı dokununca panoya yazar.
import { gunlereCevir, kapsam, ornekHam } from './saglik.js';

const $ = i => document.getElementById(i);
const kap = window.Capacitor, telefonda = !!kap?.isNativePlatform?.();
const Saglik = telefonda ? (kap.Plugins?.Saglik ?? kap.registerPlugin?.('Saglik')) : null;
const iPhone = kap?.getPlatform?.() === 'ios';
const T = {
  tr: { alt: 'Sağlık verisi denemesi', bagla: ['Sağlık verini bağla', 'Adım, tempolu dakika, kat, uyku ve kuvvet çalışması okunur. Veri bu telefonda kalır.', 'Bağla'],
    oku: 'Okunuyor…', hazir: ['Son 7 gün', iPhone ? 'Bu değerleri Sağlık uygulamasındakilerle karşılaştır.' : 'Bu değerleri Health Connect’teki kayıtlarla karşılaştır.', 'Yenile', 'Değerleri kopyala'], kopya: 'Kopyalandı', kopyaYok: 'Kopyalanamadı',
    bos: ['Veri gelmedi', iPhone ? 'Kayıt yok ya da izin kapalı. Ayarlar › Uygulamalar › Sağlık › Veri Erişimi ve Aygıtlar › Sofra yolundan izinleri aç, sonra yenile.' : 'Kayıt yok ya da izin kapalı. Telefon adımı ilk izinden sonra saymaya başlar; biraz yürü, sonra yenile.', 'Yenile', 'Health Connect’i aç'],
    kur: ['Health Connect gerekli', 'Bu telefonda Health Connect kurulu ya da güncel değil. Play’den kur, sonra buraya dön.', 'Play’de aç', 'Yenile'],
    yok: ['Bu cihazda sağlık verisi yok', 'Telefonun sağlık verisi okumayı desteklemiyor.', 'Yenile'], kilit: ['Telefon kilitliydi', 'Sağlık verisi kilitliyken okunamaz.', 'Yenile'], hata: ['Okunamadı', '', 'Yenile'],
    sutun: ['Gün', 'Adım', 'Dakika', 'Kat', 'Uyku', 'Kuvvet'], bugun: 'bugün', var: 'Var', yokk: 'Yok', kapsam: 'Son 28 günde veri gelen gün', kap: { adim: 'Adım', dk: 'Tempolu dakika', kat: 'Çıkılan kat', uyku: 'Uyku', guc: 'Kuvvet çalışması' },
    ornek: 'Tarayıcıda açıldığı için örnek değerler gösteriliyor.', imza: 'Bir Mr. Anduv! yapımıdır.' },
  en: { alt: 'Health data test', bagla: ['Connect your health data', 'Steps, brisk minutes, floors, sleep and strength sessions are read. Data stays on this phone.', 'Connect'],
    oku: 'Reading…', hazir: ['Last 7 days', iPhone ? 'Compare these values with the Health app.' : 'Compare these values with the records in Health Connect.', 'Refresh', 'Copy values'], kopya: 'Copied', kopyaYok: 'Could not copy',
    bos: ['No data arrived', iPhone ? 'There are no records or access is off. Turn access on in Settings › Apps › Health › Data Access & Devices › Sofra, then refresh.' : 'There are no records or access is off. The phone starts counting steps after the first permission; walk a little, then refresh.', 'Refresh', 'Open Health Connect'],
    kur: ['Health Connect is needed', 'Health Connect is missing or out of date on this phone. Install it from Play, then come back.', 'Open in Play', 'Refresh'],
    yok: ['No health data on this device', 'Your phone does not support reading health data.', 'Refresh'], kilit: ['The phone was locked', 'Health data cannot be read while locked.', 'Refresh'], hata: ['Could not read', '', 'Refresh'],
    sutun: ['Day', 'Steps', 'Min', 'Floors', 'Sleep', 'Gym'], bugun: 'today', var: 'Yes', yokk: 'No', kapsam: 'Days with data in the last 28', kap: { adim: 'Steps', dk: 'Brisk minutes', kat: 'Floors climbed', uyku: 'Sleep', guc: 'Strength sessions' },
    ornek: 'Sample values are shown because this is open in a browser.', imza: 'A Mr. Anduv! production.' }
};
let dil = 'tr', gunler = [], son = null;
const yerel = () => (dil === 'tr' ? 'tr-TR' : 'en-GB');
const sayi = v => (v == null ? '–' : Math.round(v).toLocaleString(yerel()));
const sure = v => { if (v == null) return '–'; const d = Math.round(v * 60); return `${d / 60 | 0}:${String(d % 60).padStart(2, '0')}`; };
const saat = v => { const d = Math.round(v * 60) % 1440; return `${String(d / 60 | 0).padStart(2, '0')}:${String(d % 60).padStart(2, '0')}`; };
const ogesi = (ad, yazi) => { const e = document.createElement(ad); if (yazi != null) e.textContent = yazi; return e; };

function kart(ad, bir, iki, ek) {
  const [b, y, d1, d2] = T[dil][ad]; son = { ad, bir, iki, ek };
  $('d-bas').textContent = b; $('d-yazi').textContent = ek ?? y;
  $('d-1').textContent = d1; $('d-1').onclick = bir; $('d-1').disabled = false;
  $('d-2').hidden = !iki; if (iki) { $('d-2').textContent = d2; $('d-2').onclick = iki; }
}
function ciz() {
  const t = T[dil], yedi = gunler.slice(-7).reverse(), tb = ogesi('table'), bas = ogesi('tr');
  t.sutun.forEach(s => { const h = ogesi('th', s); h.scope = 'col'; bas.append(h); }); tb.append(bas);
  for (const g of yedi) {
    const [y, a, d] = g.gun.split('-').map(Number), r = ogesi('tr');
    const gun = ogesi('td', new Date(y, a - 1, d).toLocaleDateString(yerel(), { day: 'numeric', month: 'short' })); if (g.bugun) gun.append(ogesi('small', t.bugun));
    const uyku = ogesi('td', sure(g.uyku)); if (g.yatis != null) uyku.append(ogesi('small', saat(g.yatis)));
    r.append(gun, ogesi('td', sayi(g.adim)), ogesi('td', sayi(g.dk)), ogesi('td', sayi(g.kat)), uyku, ogesi('td', g.guc == null ? '–' : g.guc ? t.var : t.yokk)); tb.append(r);
  }
  $('tablo').replaceChildren(tb); $('tablo').hidden = false;
  const k = kapsam(gunler.filter(g => !g.bugun)), l = ogesi('dl'); for (const a in t.kap) l.append(ogesi('dt', t.kap[a]), ogesi('dd', `${k[a]} / 28`));
  $('kapsam').replaceChildren(ogesi('h2', t.kapsam), l); $('kapsam').hidden = false;
}
async function kopyala() {
  const m = ['gun\tadim\tdk\tdkKaynak\tkat\tuyku\tyatis\tuykuKaynak\tguc', ...gunler.slice(-7).map(g => [g.gun, g.adim, g.dk, g.dkKaynak, g.kat, g.uyku, g.yatis, g.uykuKaynak, g.guc].map(v => v ?? '-').join('\t'))].join('\n');
  let ok = true; try { await navigator.clipboard.writeText(m); } catch { ok = false; }
  $('d-2').textContent = T[dil][ok ? 'kopya' : 'kopyaYok'];
}
let okunuyor = false;
async function oku() {
  if (okunuyor) return; okunuyor = true; $('d-1').disabled = true; $('d-1').textContent = T[dil].oku;
  try {
    gunler = gunlereCevir(Saglik ? await Saglik.oku({ gun: 29 }) : ornekHam());
    if (Object.values(kapsam(gunler)).some(Boolean)) { ciz(); kart('hazir', oku, kopyala, Saglik ? undefined : T[dil].ornek); }
    else { $('tablo').hidden = $('kapsam').hidden = true; kart('bos', oku, iPhone ? null : () => Saglik.ayarlariAc()); }
  } catch (e) { $('tablo').hidden = $('kapsam').hidden = true; if (e.code === 'KILITLI') kart('kilit', oku); else kart('hata', oku, null, String(e.message || e)); }
  finally { okunuyor = false; }
}
async function bak(d) {
  try {
    d ??= Saglik ? await Saglik.durum() : { durum: 'soruldu' };
    if (d.durum === 'kur') kart('kur', () => Saglik.ayarlariAc(), () => bak());
    else if (d.durum === 'yok') kart('yok', () => bak());
    else if (d.durum === 'sorulmadi') kart('bagla', bagla);
    else await oku();
  } catch (e) { kart('hata', () => bak(), null, String(e.message || e)); }
}
async function bagla() {
  try { const d = await Saglik.izinIste(); if (d.durum === 'sorulmadi') await oku(); else await bak(d); }
  catch (e) { kart('hata', bagla, null, String(e.message || e)); }
}
function ac(d) { dil = d; document.documentElement.lang = d; $('dil').hidden = true; $('app').hidden = false; $('alt').textContent = T[d].alt; $('imza').textContent = T[d].imza; bak(); }
$('dil-tr').onclick = () => ac('tr'); $('dil-en').onclick = () => ac('en');
// Uygulamaya dönünce değerler tazelenir (izin ayarlardan açılmış ya da Health Connect kurulmuş olabilir)
document.addEventListener('visibilitychange', () => { if (!document.hidden && !$('app').hidden && Saglik && ['hazir', 'bos', 'kur', 'kilit'].includes(son?.ad)) bak(); });
