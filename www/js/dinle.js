// Sesli meal: "Dinle" ekranı, Bugün kartı, sure sayfası düğmesi ve alttaki oynatıcı çubuğu (Nutuk Salonu'ndaki düzen).
// Kayıtlar: ses/meal/tr/<sure>.mp3; liste ve süreler ses/meal/liste.json (araclar/meal_ses_uret.py).
// Rowwad meali, kelimesi kelimesine; yapımcının kendi sesiyle yapay zekâ seslendirmesi. Kur'an tilaveti değildir.

let liste = null, calar = null, simdiki = 0, bekle = [], surelerAd = () => "";
const DUR = "⏹︎", OYNA = "▶︎", ILERI = "⏭︎";
const NOT = "Rowwad meali, kelimesi kelimesine. Yapay zekâ ile seslendirilmiştir; Kur'an tilaveti değildir.";

export const var_ = (no) => !!(liste && liste.tr.includes(Number(no)));
export const sesliler = () => (liste ? liste.tr.slice() : []);
const sn = (no) => (liste && liste.sure && liste.sure[no]) || 0;
export const dk = (s) => (s ? `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, "0")}` : "");
export const toplamDk = () => Math.round(sesliler().reduce((t, n) => t + sn(n), 0) / 60);

export async function kur(adFn, hazir) {
  surelerAd = adFn;
  try {
    const r = await fetch("ses/meal/liste.json");
    if (r.ok) { const j = await r.json(); if (Array.isArray(j.tr)) liste = j; }
  } catch { /* ses yok */ }
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-dinle]");
    if (b) { e.preventDefault(); const no = Number(b.dataset.dinle); simdiki === no && calar && !calar.paused ? durdur() : cal(no, b.dataset.kuyruk ? b.dataset.kuyruk.split(",").map(Number) : []); }
  });
  if (liste && hazir) hazir();
}

function cubuk() {
  let c = document.getElementById("oynatici");
  if (!c) {
    c = document.createElement("div"); c.id = "oynatici"; c.hidden = true;
    c.innerHTML = `<div class="oy-ilerle"><i></i></div><div class="oy-ic"><span class="oy-ikon">🎧</span>
      <a class="oy-yazi" href="#/dinle"><b></b><small>${NOT}</small></a>
      <button class="oy-btn" data-oy="oynat" aria-label="Oynat / Duraklat"></button>
      <button class="oy-btn" data-oy="ileri" aria-label="Sonraki">${ILERI}</button>
      <button class="oy-btn kapat" data-oy="kapat" aria-label="Durdur">✕</button></div>`;
    document.body.appendChild(c);
    c.addEventListener("click", (e) => {
      const b = e.target.closest("[data-oy]");
      if (!b) return;
      if (b.dataset.oy === "oynat" && calar) calar.paused ? calar.play().catch(() => {}) : calar.pause();
      if (b.dataset.oy === "ileri") sonraki();
      if (b.dataset.oy === "kapat") durdur();
    });
  }
  return c;
}

export function guncelle() {
  const c = cubuk();
  c.hidden = !simdiki; document.body.classList.toggle("oynatici-acik", !!simdiki);
  if (simdiki) {
    c.querySelector(".oy-yazi b").textContent = `${surelerAd(simdiki)} Sûresi · meal`;
    c.querySelector('[data-oy="oynat"]').innerHTML = calar && !calar.paused ? '<span class="oy-mola"></span>' : OYNA;
    c.querySelector('[data-oy="ileri"]').hidden = !bekle.length;
  }
  document.querySelectorAll("[data-dinle]").forEach((b) => {
    const on = Number(b.dataset.dinle) === simdiki && calar && !calar.paused;
    b.classList.toggle("on", !!on);
    const et = b.querySelector(".dn-et");
    if (et) et.textContent = on ? `${DUR} Durdur` : `🔊 Dinle`;
  });
}

function cal(no, kuyruk = []) {
  if (!var_(no)) return;
  if (calar) { try { calar.pause(); } catch { /* yok */ } }
  simdiki = no; bekle = kuyruk.filter((n) => n !== no && var_(n));
  const a = new Audio(`ses/meal/tr/${no}.mp3`);
  calar = a; a.preload = "auto";
  a.addEventListener("timeupdate", () => {
    const i = document.querySelector("#oynatici .oy-ilerle i");
    if (a === calar && i && a.duration) i.style.width = `${(100 * a.currentTime / a.duration).toFixed(1)}%`;
  });
  a.addEventListener("play", () => a === calar && guncelle());
  a.addEventListener("pause", () => a === calar && guncelle());
  a.addEventListener("ended", () => { if (a === calar) (bekle.length ? sonraki() : durdur()); });
  a.play().catch(() => guncelle());
  try {
    if ("mediaSession" in navigator) {
      navigator.mediaSession.metadata = new MediaMetadata({ title: `${surelerAd(no)} Sûresi · meal`, artist: "Yaşam Rehberi" });
      navigator.mediaSession.setActionHandler("nexttrack", bekle.length ? sonraki : null);
    }
  } catch { /* desteklenmiyor */ }
  guncelle();
}
function sonraki() { const n = bekle.shift(); n ? cal(n, bekle) : durdur(); }
export function durdur() {
  if (calar) { try { calar.pause(); } catch { /* yok */ } }
  calar = null; simdiki = 0; bekle = []; guncelle();
}

// Bugün ekranındaki kart
export function bugunKart() {
  if (!liste || !liste.tr.length) return "";
  const n = liste.tr.length;
  return `<a class="panel dinle-kart" href="#/dinle"><span class="dk-ikon">🎧</span><span class="dk-yazi"><b>Sesli meal</b>
    <small>${n} sure · ${toplamDk()} dakika · Fâtiha, Yâsîn ve Amme cüzü</small></span><span class="btn-go dk-b">DİNLE</span></a>`;
}

// Sure sayfasındaki düğme
export function sureDugme(no) {
  if (!var_(no)) return "";
  const sonraki = liste.tr.filter((n) => n > no);
  return `<section class="panel meal-ses"><div class="panel-b dn-sat">
    <button class="btn-go dn-b" data-dinle="${no}" data-kuyruk="${sonraki.join(",")}"><span class="dn-et">🔊 Dinle</span></button>
    <span class="dn-sure">Meal · ${dk(sn(no))}</span></div>
    <div class="dn-not">${NOT}</div></section>`;
}

// Dinle ekranı
export function dinleView(topbar, ad) {
  const tum = sesliler();
  const amme = tum.filter((n) => n >= 78);
  const satir = (n) => `<div class="row dn-row"><span class="dn-ad"><b>${ad(n)}</b><small>${n}. sure · ${dk(sn(n))}</small></span>
    <a class="btn-light dn-oku" href="#/sure/${n}">Oku</a>
    <button class="btn-go dn-b" data-dinle="${n}" data-kuyruk="${tum.filter((x) => x > n).join(",")}"><span class="dn-et">🔊 Dinle</span></button></div>`;
  return `${topbar("Sureler")}
  <section class="band"><div class="eyebrow">Meal · senin için okunuyor</div><h1>Sesli meal</h1></section>
  <main class="content">
    <section class="panel"><div class="panel-b">
      <p style="margin:0 0 10px">Yolda, namazdan sonra ya da yatmadan önce dinle. Biri bitince sıradaki başlar; ekranı kilitlesen de çalmaya devam eder.</p>
      ${amme.length ? `<button class="btn-go" data-dinle="${amme[0]}" data-kuyruk="${amme.join(",")}"><span class="dn-et">🔊 Dinle</span> · Amme cüzü baştan (${amme.length} sure)</button>` : ""}
      <div class="dn-not">${NOT}</div></div></section>
    <section class="panel"><div class="panel-h">Sureler</div><div class="rows">${tum.map(satir).join("")}</div></section>
  </main>`;
}
