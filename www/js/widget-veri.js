// Widget verisi (Aralık 2026 tam tarama): ana ekran / kilit ekranı widget'ları uygulamanın gösterdiğiyle aynı şeyi göstersin.
// Uygulama, seçili konumu, dili ve önümüzdeki GUN günün altı vaktini (uygulamanın kendi hesabıyla, adhan "Turkey")
// telefonun kalıcı deposuna "widget" anahtarıyla yazar. Android widget'ı tabloyu okur; iOS'ta uygulama kabuğu
// konumu ve dili ortak anahtarlığa (widget'ın da okuyabildiği) aktarır. Ağ yok, veri telefondan çıkmaz.
import * as V from "./vakit.js";

export const GUN = 400;
const SURUM = 1;

/** Türkiye takvim günü {y, m, d} (UTC+3) */
function trGun(ms) { const t = new Date(ms + 3 * 3600e3); return { y: t.getUTCFullYear(), m: t.getUTCMonth() + 1, d: t.getUTCDate() }; }
const gunBasi = (g) => Date.UTC(g.y, g.m - 1, g.d) - 3 * 3600e3;
const pad = (n) => String(n).padStart(2, "0");

/** Bir konum için GUN günlük tablo: [imsak, güneş, öğle, ikindi, akşam, yatsı] dakika (Türkiye saati, gece yarısından) */
export function tablo(lat, lon, simdi = Date.now(), gun = GUN) {
  const g0 = trGun(simdi), v = [];
  for (let i = 0; i < gun; i++) {
    const t = new Date(Date.UTC(g0.y, g0.m - 1, g0.d + i));
    const g = { y: t.getUTCFullYear(), m: t.getUTCMonth() + 1, d: t.getUTCDate() };
    const z = V.times(lat, lon, new Date(g.y, g.m - 1, g.d, 12));
    const b = gunBasi(g);
    for (const k of ["imsak", "gunes", "ogle", "ikindi", "aksam", "yatsi"]) v.push(Math.round((z[k] - b) / 60000));
  }
  return { gun0: `${g0.y}-${pad(g0.m)}-${pad(g0.d)}`, v };
}

/** Gerekirse yeniden yazar: konum ya da dil değiştiyse, tablo yoksa ya da 30 günden eskiyse. */
export async function yaz(store, konum, dil, simdi = Date.now()) {
  const eski = await store.get("widget", null);
  const lat = konum && Number.isFinite(konum.lat) ? +konum.lat.toFixed(4) : null;
  const lon = konum && Number.isFinite(konum.lon) ? +konum.lon.toFixed(4) : null;
  const g0 = trGun(simdi), bugun = `${g0.y}-${pad(g0.m)}-${pad(g0.d)}`;
  const yasli = !eski?.gun0 || (Date.parse(bugun) - Date.parse(eski.gun0)) / 864e5 > 30;
  const ad = konum?.ad || null;   // il seçildiyse il adı; GPS'te widget adı kendisi bulur
  if (eski && eski.surum === SURUM && eski.lat === lat && eski.lon === lon && eski.dil === dil && (eski.ad || null) === ad && !yasli) return false;
  const veri = { surum: SURUM, lat, lon, dil, ad, yazildi: simdi };
  if (lat != null) Object.assign(veri, tablo(lat, lon, simdi));
  await store.set("widget", veri);
  return true;
}
