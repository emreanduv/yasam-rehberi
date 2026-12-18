// Cuma hutbesi: Diyanet İşleri Başkanlığı'nın herkese açık hutbe listesinden başlık, tarih, kısa alıntı ve resmî
// bağlantılar (araclar/hutbe_cek.py → www/hutbe/son.json, her perşembe/cuma GitHub Actions ile güncellenir).
// Metin değiştirilmez, özetlenmez; tam metin ve ses Diyanet'in resmî sayfasında açılır. "Diyanet" yalnız kaynak olarak anılır.
// Ağ: yalnız bu herkese açık JSON indirilir; hiçbir kişisel veri gönderilmez.

const UZAK = "https://raw.githubusercontent.com/emreanduv/yasam-rehberi/main/www/hutbe/son.json";
const YEREL = "hutbe/son.json";
const ANAHTAR = "yr:hutbe";
export const HUTBE_BASE = 6000;
let veri = null;

const gecerli = (j) => j && j.son && /^\d{4}-\d{2}-\d{2}$/.test(j.son.tarih) && typeof j.son.baslik === "string";
const guvenli = (u) => (typeof u === "string" && /^https:\/\/(dinhizmetleri|www2?)\.diyanet\.gov\.tr\//.test(u) ? u : "");

export async function yukle() {
  try { const c = JSON.parse(localStorage.getItem(ANAHTAR) || "null"); if (gecerli(c)) veri = c; } catch { /* yok */ }
  const getir = async (url, ms) => {
    const ac = new AbortController(); const t = setTimeout(() => ac.abort(), ms);
    try { const r = await fetch(url, { cache: "no-store", signal: ac.signal }); return r.ok ? await r.json() : null; } catch { return null; } finally { clearTimeout(t); }
  };
  let j = await getir(UZAK, 8000);
  if (!gecerli(j)) j = await getir(YEREL, 3000);
  if (gecerli(j) && (!veri || j.son.tarih >= veri.son.tarih)) {
    veri = j;
    try { localStorage.setItem(ANAHTAR, JSON.stringify(j)); } catch { /* dolu */ }
  }
  return veri;
}
export const bilgi = () => veri;

const gun = (s) => { const [y, a, g] = s.split("-").map(Number); return new Date(y, a - 1, g); };
const cumaMi = (s) => gun(s).getDay() === 5;
const tur = (s, en) => (cumaMi(s.tarih) ? (en ? "Friday sermon" : "Cuma hutbesi") : (en ? "Eid sermon" : "Bayram hutbesi"));
export const tarihYaz = (s, en) => gun(s).toLocaleDateString(en ? "en-GB" : "tr-TR", { day: "numeric", month: "long", year: "numeric" });

// Bu haftanın hutbesi: tarihi bugünden en çok 6 gün önce ya da ileride.
export function buHafta(simdi = new Date()) {
  if (!veri) return null;
  const fark = (gun(veri.son.tarih) - new Date(simdi.getFullYear(), simdi.getMonth(), simdi.getDate())) / 864e5;
  return fark >= -6 && fark <= 7 ? veri.son : null;
}

// Cuma sabahı 10.00'da tek bildirim (Günlük yol'un sabah ve Cuma hazırlık duraklarıyla çakışmaz).
export function bildirimListesi(en, simdi = new Date()) {
  const s = buHafta(simdi);
  if (!s) return [];
  const at = gun(s.tarih); at.setHours(10, 0, 0, 0);
  if (at <= simdi) return [];
  const al = (s.alinti || "").trim();
  const body = al
    ? `${al.length > 230 ? al.slice(0, al.lastIndexOf(" ", 226)) + " …" : al} (${en ? "Presidency of Religious Affairs" : "Diyanet İşleri Başkanlığı"})`
    : (en ? "Tap to read or listen to this week's Friday sermon from the official source." : "Hutbenin tamamını resmî kaynağından okumak ya da dinlemek için dokun.");
  return [{ id: HUTBE_BASE, at, title: `${cumaMi(s.tarih) ? (en ? "This Friday's sermon" : "Bu Cuma'nın hutbesi") : tur(s, en)}: ${s.baslik}`.slice(0, 90), body: body.slice(0, 300), extra: { git: "#/hutbe" } }];
}

// Bugün ekranı kartı
export function bugunKart(esc, en) {
  const s = buHafta();
  if (!s) return "";
  return `<a class="panel dinle-kart hutbe-kart" href="#/hutbe"><span class="dk-ikon">🕌</span><span class="dk-yazi"><b>${tur(s, en)}: ${esc(s.baslik)}</b>
    <small>${tarihYaz(s.tarih, en)} · ${en ? "official text and audio" : "resmî metin ve ses"}</small></span><span class="btn-go dk-b">${en ? "OPEN" : "AÇ"}</span></a>`;
}

export function hutbeView(topbar, esc, en) {
  if (!veri) return `${topbar(en ? "Today" : "Bugün")}<section class="band"><div class="eyebrow">${en ? "Friday" : "Cuma"}</div><h1>${en ? "Friday sermon" : "Cuma hutbesi"}</h1></section>
    <main class="content"><div class="empty">${en ? "The sermon information could not be loaded. Check your connection and try again." : "Hutbe bilgisi alınamadı. İnternet bağlantını kontrol edip yeniden dene."}</div></main>`;
  const s = veri.son, pdf = guvenli(s.pdf), ses = guvenli(s.ses), sayfa = guvenli(veri.kaynakSayfa);
  const onceki = (veri.onceki || []).map((h) => `<div class="row dn-row"><span class="dn-ad"><b>${esc(h.baslik)}</b><small>${tarihYaz(h.tarih, en)}</small></span>
    ${guvenli(h.ses) ? `<a class="btn-light dn-oku" href="${esc(guvenli(h.ses))}" target="_blank" rel="noopener">${en ? "Listen" : "Dinle"} ↗</a>` : ""}</div>`).join("");
  return `${topbar(en ? "Today" : "Bugün")}
  <section class="band"><div class="eyebrow">${tarihYaz(s.tarih, en)} · ${tur(s, en)}</div><h1>${esc(s.baslik)}</h1></section>
  <main class="content">
    ${s.alinti ? `<section class="panel"><div class="panel-b"><blockquote class="hutbe-alinti">“${esc(s.alinti)}”</blockquote>
      <div class="dn-not">${en ? "Opening of the sermon, quoted as published." : "Hutbenin girişinden, yayımlandığı gibi."} — ${en ? "Presidency of Religious Affairs (Diyanet)" : "Diyanet İşleri Başkanlığı"}</div></div></section>` : ""}
    <section class="panel"><div class="panel-b hutbe-dugmeler">
      ${pdf ? `<a class="btn-go" href="${esc(pdf)}" target="_blank" rel="noopener">📄 ${en ? "Read the full sermon" : "Hutbenin tamamını oku"} ↗</a>` : ""}
      ${ses ? `<a class="btn-go" href="${esc(ses)}" target="_blank" rel="noopener">🔊 ${en ? "Listen to the sermon" : "Sesli hutbeyi dinle"} ↗</a>` : ""}
      ${sayfa ? `<a class="btn-light" href="${esc(sayfa)}" target="_blank" rel="noopener">${en ? "All sermons (official page)" : "Bütün hutbeler (resmî sayfa)"} ↗</a>` : ""}
      <div class="dn-not">${en
        ? "Title and opening are taken unchanged from the publicly available list of the Presidency of Religious Affairs of Türkiye; the full text and audio open on its official website. This app is not affiliated with the Presidency."
        : "Başlık ve giriş, Diyanet İşleri Başkanlığı'nın herkese açık hutbe listesinden değiştirilmeden alınır; tam metin ve ses Başkanlığın resmî sitesinde açılır. Bu uygulama Başkanlığın resmî uygulaması değildir."}</div>
    </div></section>
    ${onceki ? `<section class="panel"><div class="panel-h">${en ? "Previous sermons" : "Önceki hutbeler"}</div><div class="rows">${onceki}</div></section>` : ""}
  </main>`;
}
