// Widget verisi: tablo cihazın saat diliminden bağımsız, uygulamanın kendi vakitleriyle birebir (TZ=... node test/widget.mjs)
import { tablo } from "../www/js/widget-veri.js";
import * as V from "../www/js/vakit.js";
const t = tablo(39.93, 32.86, Date.UTC(2027, 2, 10, 21, 30));   // Ankara, TR saatiyle 11 Mart 00.30
if (t.gun0 !== "2027-03-11") throw new Error("gün başı TR saatine göre değil: " + t.gun0);
for (const i of [0, 1, 100, 399]) {
  const g = new Date(Date.UTC(2027, 2, 11 + i)); const y = g.getUTCFullYear(), m = g.getUTCMonth(), d = g.getUTCDate();
  const z = V.times(39.93, 32.86, new Date(y, m, d, 12)), b = Date.UTC(y, m, d) - 3 * 3600e3;
  const bek = ["imsak", "gunes", "ogle", "ikindi", "aksam", "yatsi"].map((k) => Math.round((z[k] - b) / 60000));
  const al = t.v.slice(i * 6, i * 6 + 6);
  if (al.join() !== bek.join()) throw new Error(`gün ${i}: ${al} ≠ ${bek}`);
}
console.log(`widget tablosu: ${t.v.length / 6} gün, uygulamayla birebir (TZ=${process.env.TZ || "yerel"})`);

import assert from "node:assert/strict";
import { ILLER, ILLER_SIRALI } from "../www/js/iller.js";
import { yaz } from "../www/js/widget-veri.js";
assert.equal(ILLER_SIRALI.length, 81);
assert.equal(new Set(ILLER_SIRALI.map(([n]) => n)).size, 81);
for (const [n, ad] of ILLER_SIRALI) assert.equal(ILLER[n - 1][0], ad);
assert.deepEqual(ILLER_SIRALI.at(-1), [67, "Zonguldak"]);
let kayit;
const depo = { get: async () => kayit, set: async (_, v) => { kayit = v; } };
const konum = { lat: 39.93, lon: 32.86, ad: "Ankara" };
const an = Date.UTC(2027, 2, 10, 21, 30);
assert.equal(await yaz(depo, konum, "tr", an), true);
assert.equal(kayit.v.length, 2400);
assert.equal(await yaz(depo, konum, "tr", an), false);
assert.equal(await yaz(depo, konum, "en", an), true);
assert.equal(kayit.dil, "en");
assert.equal(await yaz(depo, { ...konum, ad: null }, "en", an), true);
assert.equal(kayit.ad, null);
assert.equal(await yaz(depo, null, "en", an), true);
assert.equal(kayit.v, undefined);
console.log("81 il, dil değişimi, elle seçim → GPS → konumsuz geçti");
