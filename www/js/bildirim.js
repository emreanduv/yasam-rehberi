// Yerel bildirimler (Capacitor LocalNotifications). Bildirimler telefonun kendisine kurulur;
// sunucu yok, uygulama kapalıyken ve internetsiz de çalar.
import { ID_BASE } from "./vakit.js";

const LN = () => window.Capacitor?.Plugins?.LocalNotifications;
const KANAL = "vakit";
const SES = "dit.wav";
// Bildirim sesleri: "dit" kısa ses · "ezan" vakit girince ezan (30 sn; Wikimedia Commons, CC0) · "sistem" telefonun sesi.
// Android'de ses kanala bağlıdır: her ses için ayrı kanal.
// "ezan2": ikinci okuyuş için ayrılmış yer; ses dosyası hazır olunca KANALLAR/IOS_SES'e eklenir (araclar/ezan2-hazirla.sh).
// "anons": vakit girince kısa sesli anons ("Öğle vakti girdi."), her vakte kendi kaydı (ElevenLabs, kendi ses modelimiz).
const IOS_SES = { dit: "dit.wav", ezan: "ezan.caf", sistem: undefined };
const KANALLAR = { dit: [KANAL, "dit.wav", "Vakit girdiğinde kısa bir ses"], ezan: ["vakit-ezan", "ezan.ogg", "Vakit girince ezan sesi"], sistem: ["vakit-sistem", undefined, "Telefonun bildirim sesi"] };
const KANAL_AD = { dit: "Namaz vakitleri", ezan: "Namaz vakitleri · ezan", ezan2: "Namaz vakitleri · ezan (ikinci okuyuş)", sistem: "Namaz vakitleri · telefon sesi" };
export const ANONS_VAKIT = ["imsak", "gunes", "ogle", "ikindi", "aksam", "yatsi"];
const ANONS_AD = { imsak: "İmsak", gunes: "Güneş", ogle: "Öğle", ikindi: "İkindi", aksam: "Akşam", yatsi: "Yatsı" };
for (const k of ANONS_VAKIT) {
  IOS_SES[`anons_${k}`] = `anons_${k}.caf`;
  KANALLAR[`anons_${k}`] = [`vakit-anons-${k}`, `anons_${k}.ogg`, `${ANONS_AD[k]} vakti girince sesli anons`];
  KANAL_AD[`anons_${k}`] = `Namaz vakitleri · ${ANONS_AD[k]} anonsu`;
}
export const ezanMi = (ses) => ses === "ezan" || ses === "ezan2";
/** vakit girince özel ses çalan seçenekler (önceden hatırlatmada kısa ses kalır) */
export const vakitSesli = (ses) => ezanMi(ses) || ses === "anons";
const sesSec = (ses, n) => {
  if (ses === "anons") return n.vk && KANALLAR[`anons_${n.vk}`] ? `anons_${n.vk}` : "dit";
  if (ezanMi(ses) && !n.ezan) return "dit";
  return KANALLAR[ses] ? ses : "dit";
};
const sesBilgi = (ses) => ({ sound: android() ? KANALLAR[ses][1] : IOS_SES[ses], channelId: KANALLAR[ses][0] });

export const destekli = () => !!LN();
const android = () => window.Capacitor?.getPlatform?.() === "android";

/** İzin sormadan: bildirim izni zaten verilmiş mi? (öğüt gibi kendiliğinden kurulanlar için) */
export async function izinVar() {
  const ln = LN();
  if (!ln) return false;
  try { return (await ln.checkPermissions()).display === "granted"; } catch { return false; }
}

export async function izinIste() {
  const ln = LN();
  if (!ln) return false;
  let p = await ln.checkPermissions();
  if (p.display !== "granted") p = await ln.requestPermissions();
  if (p.display !== "granted") return false;
  if (android()) {
    try {
      for (const [ses, [id, sound, description]] of Object.entries(KANALLAR))
        await ln.createChannel({ id, name: KANAL_AD[ses],
          description, importance: 5, ...(sound ? { sound } : {}), vibration: true, visibility: 1 });
    } catch { /* kanal zaten var */ }
  }
  return true;
}

// Android 12+: dakikası dakikasına bildirim için "alarm ve hatırlatıcı" izni
export async function tamZamanli() {
  const ln = LN();
  if (!ln || !android() || !ln.checkExactNotificationSetting) return true;
  try { return (await ln.checkExactNotificationSetting()).exact_alarm === "granted"; } catch { return true; }
}
export async function tamZamanliAyar() {
  try { await LN()?.changeExactNotificationSetting(); } catch { /* yoksay */ }
}

// Kimlik aralıkları: 1000–1999 namaz vakitleri, 2000–2999 Saat hatırlatıcıları, 3000–3999 tesbihat hatırlatması.
// Her modül yalnız kendi aralığını siler ve kurar.
async function bizimBekleyenler(base) {
  const ln = LN();
  const { notifications } = await ln.getPending();
  return notifications.filter((n) => n.id >= base && n.id < base + 1000);
}

// Aynı anda açılış ve ayar değişimi olursa iptal/kur çiftlerini sırayla işle.
let sira = Promise.resolve();
function sirala(is) {
  const sonuc = sira.then(is);
  sira = sonuc.catch(() => {});
  return sonuc;
}
export const iptal = (base = ID_BASE) => sirala(() => temizle(base));
async function temizle(base) {
  const ln = LN();
  if (!ln) return;
  const list = await bizimBekleyenler(base);
  if (list.length) await ln.cancel({ notifications: list.map((n) => ({ id: n.id })) });
}

export const kur = (list, base = ID_BASE, ses = "dit") => sirala(async () => {
  const ln = LN();
  if (!ln) return 0;
  await temizle(base);
  if (window.Capacitor?.getPlatform?.() === "ios") {
    // 35 vakit + 6 saat + 6 tesbihat + 3 öğüt + 12 yol + 1 Cuma hutbesi. Deneme için 1 yer.
    const limit = { [ID_BASE]: 35, 2000: 6, 3000: 6, 4000: 3, 5000: 12, 6000: 1 };
    const kalan = 63 - (await ln.getPending()).notifications.length;
    list = list.slice(0, Math.max(0, Math.min(kalan, limit[base] ?? 0)));
  }
  if (!list.length) return 0;
  await ln.schedule({
    notifications: list.map((n) => ({
      id: n.id, title: n.title, body: n.body,
      schedule: { at: n.at, allowWhileIdle: true },
      ...sesBilgi(sesSec(ses, n)),
      ...(n.extra ? { extra: n.extra } : {}),
    })),
  });
  return list.length;
});

export const deneme = (ses = "dit") => sirala(async () => {
  const ln = LN();
  if (!ln) return false;
  if (window.Capacitor?.getPlatform?.() === "ios" && (await ln.getPending()).notifications.length >= 64) return false;
  await ln.schedule({ notifications: [{ id: ID_BASE + 999, title: "Deneme · Yaşam Rehberi", body: "Vakit bildirimleri böyle gelecek.",
    schedule: { at: new Date(Date.now() + 5000), allowWhileIdle: true }, ...sesBilgi(sesSec(ses, { vk: "ogle", ezan: true })) }] });
  return true;
});
