// Kur'an'dan dualar, yakındaki camiler, zekât ve fitre (1.8.3)
// Dualar uygulamanın kendi Kur'an verisinden gelir (ayet + meal, kaynağıyla); metin uydurulmaz.
export const DUALAR = [
  ["Dünya ve ahiret", [[2, 201], [2, 127], [2, 286], [3, 8], [3, 193], [3, 194], [7, 126]]],
  ["Bağışlanma", [[7, 23], [3, 16], [3, 147], [23, 118], [66, 8], [59, 10]]],
  ["Anne baba ve aile", [[17, 24], [14, 40], [14, 41], [25, 74], [46, 15], [71, 28]]],
  ["İlim ve iş", [[20, 114], [20, 25], [20, 26], [20, 27], [20, 28], [18, 10]]],
  ["Sıkıntıda", [[21, 87], [21, 89], [28, 24], [2, 250], [10, 85], [10, 86], [25, 65]]],
];

// --- Yakındaki camiler: OpenStreetMap (ODbL), Overpass ---
// Gizlilik: sunucuya yalnız yaklaşık (yuvarlanmış, ~1 km) konum gider; mesafe ve yön telefonda hesaplanır.
const onbellek = new Map();
const rad = (d) => (d * Math.PI) / 180;
export function mesafe(a, b, c, d) {
  const R = 6371000, x = rad(c - a), y = rad(d - b);
  const h = Math.sin(x / 2) ** 2 + Math.cos(rad(a)) * Math.cos(rad(c)) * Math.sin(y / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}
export function yon(a, b, c, d) {
  const y = Math.sin(rad(d - b)) * Math.cos(rad(c));
  const x = Math.cos(rad(a)) * Math.sin(rad(c)) - Math.sin(rad(a)) * Math.cos(rad(c)) * Math.cos(rad(d - b));
  return ((Math.atan2(y, x) * 180) / Math.PI + 360) % 360;
}
const YONLER = ["kuzey", "kuzeydoğu", "doğu", "güneydoğu", "güney", "güneybatı", "batı", "kuzeybatı"];
export const yonAdi = (deg) => YONLER[Math.round(deg / 45) % 8];

export async function yakinCamiler(lat, lon) {
  const ya = Math.round(lat * 100) / 100, yo = Math.round(lon * 100) / 100, k = ya + "," + yo;
  let ham = onbellek.get(k);
  if (!ham) {
    const q = `[out:json][timeout:12];(node["amenity"="place_of_worship"]["religion"="muslim"](around:3500,${ya},${yo});way["amenity"="place_of_worship"]["religion"="muslim"](around:3500,${ya},${yo}););out center tags 60;`;
    const r = await fetch("https://overpass-api.de/api/interpreter", { method: "POST", body: "data=" + encodeURIComponent(q), headers: { "Content-Type": "application/x-www-form-urlencoded" }, signal: AbortSignal.timeout?.(15000) });
    if (!r.ok) throw new Error("overpass " + r.status);
    ham = (await r.json()).elements || [];
    onbellek.set(k, ham);
  }
  return ham.map((e) => {
    const la = e.lat ?? e.center?.lat, lo = e.lon ?? e.center?.lon;
    if (la == null || lo == null) return null;
    const t = e.tags || {};
    return { ad: t["name:tr"] || t.name || "", lat: la, lon: lo, m: mesafe(lat, lon, la, lo), yon: yon(lat, lon, la, lo) };
  }).filter(Boolean).sort((a, b) => a.m - b.m).slice(0, 6);
}
export function haritaBag(c) {
  const p = window.Capacitor?.getPlatform?.();
  const ad = encodeURIComponent(c.ad || "Cami");
  if (p === "ios") return `https://maps.apple.com/?ll=${c.lat},${c.lon}&q=${ad}`;
  if (p === "android") return `geo:${c.lat},${c.lon}?q=${c.lat},${c.lon}(${ad})`;
  return `https://www.openstreetmap.org/?mlat=${c.lat}&mlon=${c.lon}#map=18/${c.lat}/${c.lon}`;
}
export const mesafeYaz = (m) => (m < 1000 ? `${Math.round(m / 10) * 10} m` : `${(m / 1000).toFixed(1).replace(".", ",")} km`);

// --- Zekât ve fitre ---
// Kaynak: Diyanet İşleri Başkanlığı Din İşleri Yüksek Kurulu: nisap 80,18 gr altın; zekât kırkta bir;
// fitre 2026 Ramazanı'ndan 2027 Ramazanı'na kadar kişi başı 240 TL.
export const NISAP_GR = 80.18;
export const FITRE = { tl: 240, donem: "2026 Ramazanı – 2027 Ramazanı" };
export function zekatHesap(g) {
  const n = (x) => Math.max(0, Number(x) || 0);
  const fiyat = n(g.altinFiyat);
  const varlik = n(g.nakit) + n(g.altinGr) * fiyat + n(g.diger) + n(g.alacak);
  const net = Math.max(0, varlik - n(g.borc));
  const nisapTl = fiyat ? NISAP_GR * fiyat : 0;
  const yukumlu = !!fiyat && net >= nisapTl;
  return { varlik, net, nisapTl, yukumlu, zekat: yukumlu ? net / 40 : 0, fitre: Math.max(1, Math.round(n(g.kisi) || 1)) * FITRE.tl };
}
