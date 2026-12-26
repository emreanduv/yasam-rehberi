// Kıble: konum + pusula ile Kâbe yönü. Hepsi cihazda hesaplanır; yalnız ilçe adı için koordinat telefonun harita hizmetine sorulur (yerAdi).
import { declination } from "./vendor/wmm.js";

export const KABE = { lat: 21.422487, lon: 39.826206 };
const rad = (d) => (d * Math.PI) / 180;
const deg = (r) => (r * 180) / Math.PI;
const norm = (d) => ((d % 360) + 360) % 360;

// Büyük daire başlangıç açısı: kuzeyden saat yönünde derece
export function qiblaBearing(lat, lon) {
  const f1 = rad(lat), f2 = rad(KABE.lat), dl = rad(KABE.lon - lon);
  const y = Math.sin(dl) * Math.cos(f2);
  const x = Math.cos(f1) * Math.sin(f2) - Math.sin(f1) * Math.cos(f2) * Math.cos(dl);
  return norm(deg(Math.atan2(y, x)));
}

export function distanceKm(lat, lon) {
  const f1 = rad(lat), f2 = rad(KABE.lat);
  const a = Math.sin((f2 - f1) / 2) ** 2 + Math.cos(f1) * Math.cos(f2) * Math.sin(rad(KABE.lon - lon) / 2) ** 2;
  return 6371 * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

const YONLER = ["kuzey", "kuzeydoğu", "doğu", "güneydoğu", "güney", "güneybatı", "batı", "kuzeybatı"];
export const yonAdi = (b) => YONLER[Math.round(norm(b) / 45) % 8];

// ---------------------------------------------------------------------------
// Konum: Capacitor Geolocation (telefonda), yoksa tarayıcı konumu
// ---------------------------------------------------------------------------
/** Konum izni zaten verilmiş mi (sormadan bakar): "granted" | "denied" | "prompt" */
export async function izinDurumu() {
  const Geo = window.Capacitor?.Plugins?.Geolocation;
  try {
    if (Geo) { const p = await Geo.checkPermissions(); return p.location === "granted" || p.coarseLocation === "granted" ? "granted" : (p.location === "denied" ? "denied" : "prompt"); }
    if (navigator.permissions) return (await navigator.permissions.query({ name: "geolocation" })).state;
  } catch (e) { /* bilinmiyor */ }
  return "prompt";
}

/** Koordinattan yer adı: telefonun kendi haritası (iOS CLGeocoder, Android Geocoder; koordinat Apple ya da Google hizmetine gider); ağ yoksa null */
export async function yerAdi(lat, lon) {
  const P = window.Capacitor?.Plugins?.YerAdi;
  if (!P) return null;
  try {
    const r = await P.bul({ lat, lon, dil: document.documentElement.lang === "en" ? "en" : "tr" });
    const ilce = (r.ilce || "").trim(), il = (r.il || "").trim();
    if (!ilce && !il) return null;
    return { ilce, il, ad: ilce && il && ilce !== il ? `${ilce}, ${il}` : (ilce || il) };
  } catch (e) { return null; }
}

export async function getPosition() {
  const Geo = window.Capacitor?.Plugins?.Geolocation;
  if (Geo) {
    try {
      const perm = await Geo.checkPermissions();
      if (perm.location !== "granted" && perm.coarseLocation !== "granted") {
        // Android: yalnız yaklaşık konum istenir (manifestte ACCESS_FINE_LOCATION yok); iOS'ta ikisi aynı izindir
        const android = window.Capacitor?.getPlatform?.() === "android";
        const r = await Geo.requestPermissions({ permissions: android ? ["coarseLocation"] : ["location", "coarseLocation"] });
        if (r.location !== "granted" && r.coarseLocation !== "granted") throw new Error("izin");
      }
    } catch (e) {
      if (String(e.message || e).includes("izin")) throw e;
      // web ortamında checkPermissions desteklenmeyebilir; doğrudan dene
    }
    const p = await Geo.getCurrentPosition({ enableHighAccuracy: false, timeout: 20000, maximumAge: 600000 });
    return { lat: p.coords.latitude, lon: p.coords.longitude };
  }
  if (!navigator.geolocation) throw new Error("konum yok");
  return new Promise((ok, fail) => navigator.geolocation.getCurrentPosition(
    (p) => ok({ lat: p.coords.latitude, lon: p.coords.longitude }),
    (e) => fail(new Error(e.code === 1 ? "izin" : "konum alınamadı")),
    { enableHighAccuracy: false, timeout: 20000, maximumAge: 600000 }));
}

// ---------------------------------------------------------------------------
// Pusula: iOS'ta webkitCompassHeading, Android'de deviceorientationabsolute.
// İkisi de manyetik kuzeye göre; WMM ile manyetik sapma eklenerek gerçek kuzeye çevrilir.
// ---------------------------------------------------------------------------
export async function requestCompassPermission() {
  const D = window.DeviceOrientationEvent;
  if (D && typeof D.requestPermission === "function") {
    try { return (await D.requestPermission()) === "granted"; } catch { return false; }
  }
  return true;
}

export function startCompass(onHeading) {
  let last = null;
  const screenAngle = () => (screen.orientation?.angle ?? window.orientation ?? 0) || 0;
  const push = (h) => {
    h = norm(h + screenAngle());
    // açısal yumuşatma (titremeyi azaltır)
    if (last === null) last = h;
    else { const d = ((h - last + 540) % 360) - 180; last = norm(last + d * 0.25); }
    onHeading(last);
  };
  const ios = (e) => { if (typeof e.webkitCompassHeading === "number" && !Number.isNaN(e.webkitCompassHeading)) push(e.webkitCompassHeading); };
  const abs = (e) => { if (e.absolute !== false && typeof e.alpha === "number") push(360 - e.alpha); };
  window.addEventListener("deviceorientation", ios, true);
  window.addEventListener("deviceorientationabsolute", abs, true);
  return () => {
    window.removeEventListener("deviceorientation", ios, true);
    window.removeEventListener("deviceorientationabsolute", abs, true);
  };
}

export function trueNorthOffset(lat, lon) {
  try { return declination(lat, lon, new Date()); } catch { return 0; }
}
