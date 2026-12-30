// Kur'an metni denetimi: uygulamadaki Arapça metin, özeti sabit Tanzil dosyasıyla harfi harfine aynı mı
import fs from "node:fs";
import { createHash } from "node:crypto";
const OZET = "40ae884b8d3c548acaec22a7b6ce1d70b7d7b351099ea6ed9a161feffd73d3a6";
const oku = (y) => fs.readFileSync(new URL(y, import.meta.url));
const ham = oku("../kaynak/tanzil-simple-plain-1.1.txt"), core = JSON.parse(oku("../www/data/core.json"));
const L = ham.toString("utf8").split("\n").filter((x) => /^\d/.test(x)).map((x) => x.split("|"));
let hata = 0;
const bak = (ad, ok) => { console.log(ok ? "✓" : "✗", ad); if (!ok) hata = 1; };
bak("Tanzil dosyasının özeti", createHash("sha256").update(ham).digest("hex") === OZET);
bak("114 sure, 6236 ayet", core.surahs.length === 114 && core.arabic.length === 6236 && L.length === 6236);
bak("Her surenin ayet sayısı", core.surahs.every((s) => L.filter((x) => +x[0] === s.no).length === s.count));
const fark = L.filter((x, i) => core.arabic[i] !== x.slice(2).join("|") || core.refs[i][0] !== +x[0] || core.refs[i][1] !== +x[1]).map((x) => x[0] + ":" + x[1]);
bak("Metin harfi harfine aynı" + (fark.length ? " · farklı: " + fark.slice(0, 10).join(" ") : ""), !fark.length);
bak("Web önizlemesinin verisi aynı", oku("../docs/onizleme/data/core.json").equals(oku("../www/data/core.json")));
const n = core.meta.arabic_notice || "", app = oku("../www/js/app.js").toString();
bak("Telif notu ve tanzil.net veride", /Copyright \(C\).*Tanzil Project/.test(n) && n.includes("Version 1.1") && n.includes("tanzil.net"));
bak("Telif notu kaynaklar ekranında", app.includes("arabic_notice"));
process.exit(hata);
