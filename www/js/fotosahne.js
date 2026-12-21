// Yaşam Rehberi — Bugün sahnesi, gerçek görsel (G153, 21 Aralık 2026).
// Dört fotoğraf gerçekliğinde kare (şafak, gündüz, akşam, gece), güneşin o anki gerçek yüksekliğine göre yumuşakça geçer.
// Görseller yapay zekâyla üretildi (ElevenLabs: Seedream 5 Pro + GPT Image), kurgu bir kıyı şehri; kaynak: img/sahne/KAYNAK.txt.
import * as V from "./vakit.js";

const KARE = ["safak", "gun", "aksam", "gece"];

// Güneş yüksekliğinden her karenin ağırlığı: -12° altı gece, -12..-2 alacakaranlık (sabah şafak / akşam akşam), -2..8 geçiş, 8 üstü gündüz
export function agirlik(alt, sabah) {
  const tw = sabah ? "safak" : "aksam";
  const w = { safak: 0, gun: 0, aksam: 0, gece: 0 };
  if (alt <= -12) w.gece = 1;
  else if (alt < -4) { const t = (alt + 12) / 8; w.gece = 1 - t; w[tw] = t; }
  else if (alt < 2) w[tw] = 1;
  else if (alt < 10) { const t = (alt - 2) / 8; w[tw] = 1 - t; w.gun = t; }
  else w.gun = 1;
  return w;
}

export function fotoSahneKur(kutu, bilgi) {
  const dusuk = document.documentElement.classList.contains("grafik-dusuk");
  const boy = dusuk || (window.innerWidth || 400) < 700 ? "k" : "b";
  kutu.innerHTML = KARE.map((k) => `<img class="fs-kat" data-k="${k}" alt="" decoding="async" src="img/sahne/${k}-${boy}.webp">`).join("")
    + (bilgi.mahya ? `<div class="fs-mahya">${bilgi.mahya}</div>` : "");
  const katlar = [...kutu.querySelectorAll(".fs-kat")];
  function ciz(d = new Date()) {
    const g = V.gunesKonumu(bilgi.lat, bilgi.lon, d);
    const w = agirlik(g.yukseklik, g.azimut < 180);
    // Ağır basan kare altta tam görünür, ikincisi üstte kendi ağırlığıyla: arada koyu zemin sızmaz
    const sira = [...katlar].sort((a, b) => w[b.dataset.k] - w[a.dataset.k]);
    sira.forEach((img, i) => {
      img.style.zIndex = i === 0 ? "0" : i === 1 ? "1" : "0";
      img.style.opacity = i === 0 ? "1" : i === 1 ? String(Math.round(w[img.dataset.k] * 1000) / 1000) : "0";
    });
  }
  ciz();
  const z = setInterval(() => { if (!kutu.isConnected) { clearInterval(z); return; } ciz(); }, 60000);
  return { saat: (d) => ciz(d), ciz };
}
